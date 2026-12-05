import threading
import traceback
import os

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import platform

import trimmer_core as core

DEFAULT_SRC = "/storage/emulated/0/Download/game"
DEFAULT_OUT = "/storage/emulated/0/Download/game_out"


def ask_all_files_permission():
    if platform != "android":
        return
    try:
        from jnius import autoclass
        from android import api_version
        if api_version >= 30:
            Intent = autoclass("android.content.Intent")
            Settings = autoclass("android.provider.Settings")
            Uri = autoclass("android.net.Uri")
            act = autoclass("org.kivy.android.PythonActivity").mActivity
            i = Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION)
            i.setData(Uri.parse("package:" + act.getPackageName()))
            act.startActivity(i)
        else:
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.READ_EXTERNAL_STORAGE,
                                 Permission.WRITE_EXTERNAL_STORAGE])
    except Exception:
        pass


def field(hint, text=""):
    return TextInput(hint_text=hint, text=text, multiline=False,
                     size_hint_y=None, height=96)


class TrimmerApp(App):
    def build(self):
        Window.softinput_mode = "below_target"
        root = BoxLayout(orientation="vertical", padding=12, spacing=8)
        self.src = field("Game folder", DEFAULT_SRC)
        self.out = field("Output folder", DEFAULT_OUT)
        self.keep = field("KEEP words (career player coach)")
        self.drop = field("DROP words (optional)")
        self.always = field("ALWAYS keep (.dll .exe .ini)")
        for w in (self.src, self.out, self.keep, self.drop, self.always):
            root.add_widget(w)

        row = BoxLayout(size_hint_y=None, height=110, spacing=8)
        for text, fn in (("Permission", self.perm), ("List", self.do_list),
                         ("Dry run", self.do_dry), ("RUN", self.do_run)):
            row.add_widget(Button(text=text, on_release=fn))
        root.add_widget(row)

        self.log = Label(text="Ready.", size_hint_y=None, halign="left",
                         valign="top", markup=False)
        self.log.bind(texture_size=lambda i, s: setattr(i, "height", s[1]))
        self.log.bind(width=lambda i, w: setattr(i, "text_size", (w, None)))
        sv = ScrollView()
        sv.add_widget(self.log)
        root.add_widget(sv)
        return root

    def perm(self, *_):
        ask_all_files_permission()

    def _bg(self, fn):
        self.log.text = "Working..."

        def run():
            try:
                res = fn()
            except Exception:
                res = traceback.format_exc()
            Clock.schedule_once(lambda dt: setattr(self.log, "text", res))
        threading.Thread(target=run, daemon=True).start()

    def _check(self):
        s = self.src.text.strip()
        if not os.path.isdir(s):
            raise RuntimeError("Game folder not found: " + s)
        return s

    def do_list(self, *_):
        self._bg(lambda: core.list_files(self._check()))

    def _trim(self, dry):
        s = self._check()
        return core.trim(
            s, self.out.text.strip(),
            core.split_words(self.keep.text),
            core.split_words(self.drop.text),
            core.split_words(self.always.text), dry=dry)

    def do_dry(self, *_):
        self._bg(lambda: self._trim(True))

    def do_run(self, *_):
        self._bg(lambda: self._trim(False))


if __name__ == "__main__":
    TrimmerApp().run()
