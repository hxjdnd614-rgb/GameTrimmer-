# Game Trimmer
Keeps only the game files you choose (e.g. career: player + coach) and drops the rest.
Never deletes the original: kept files are copied to the output folder.

## Get the APK from GitHub
1. Create a new GitHub repo and upload all these files (keep the `.github` folder).
2. Open the **Actions** tab -> **Build APK** -> wait (first build ~20-30 min).
3. Open the finished run -> **Artifacts** -> download `GameTrimmer-apk`, unzip, install the APK.
   (You can also press **Run workflow** to build manually.)

## Use on the phone
1. Put the game files in `Download/game`.
2. Open the app -> **Permission** -> allow all files access.
3. **List** to see what's inside.
4. Type KEEP words (career player coach), **Dry run**, then **RUN**.
Result goes to `Download/game_out` with `_trim_report.txt`.

## On PC
`python game_trimmer.py SRC OUT --keep career player coach --dry`
