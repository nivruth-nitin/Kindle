# Kindle Habit Dashboard

An old Kindle 4 turned into a habit tracker. I tick my habits in a Google Sheet, and the Kindle shows the month as a calendar with a small battery under each day.

![Habit calendar](https://nivruth-nitin.github.io/Kindle/dashboard.png)

- **Circle:** today
- **Battery:** how much of that day's habits I completed (0, 25, 50, 75 or 100%)
- **No battery:** today and future days

## How it works

```
Google Sheet  →  GitHub Actions  →  GitHub Pages  →  Kindle
(tick habits)    (draws image       (hosts image)    (checks hourly,
                  every night)                        shows changes)
```

## Files

| File | What it does |
|---|---|
| `habits.py` | Reads the sheet and works out each day's battery. Run it alone to see a text calendar. |
| `render.py` | Draws the calendar as a 600×800 grayscale image, `dashboard.png` |
| `.github/workflows/render.yml` | Runs `render.py` every night and publishes the image |
| `fonts/` | The Inter font and its licence |
| `dashboard/` | The Kindle extension, opened from KUAL |

Inside `dashboard/`:

| File | What it does |
|---|---|
| `config.xml`, `menu.json` | Add the buttons to KUAL |
| `start.sh`, `dashboard.sh` | **Start dashboard:** keeps the calendar on screen and up to date |
| `show.sh` | **Show dashboard:** shows the saved image once |
| `test.sh` | **Test download:** checks the Wi-Fi download and writes `log.txt` |

## Build it from start to finish

### 1. Create the Google Sheet

Use these columns, with `Done` last:

| Date | Habit 1 | Habit 2 | Habit 3 | Habit 4 | Done |
|---|---|---|---|---|---|
| 25/12/2026 | ☐ | ☑ | | | 50.00% |

- Dates are written as `DD/MM/YYYY`, one row per day.
- `Done` is a formula that gives the day's percentage.
- Share the sheet as **Anyone with the link: Viewer**. Anyone who has the link or the sheet ID can read it, so keep both private.

### 2. Run it on your computer

```bash
python3 -m pip install -r requirements.txt
```

Create a file called `.env` with the ID from your sheet's address. Git ignores this file.

```
SHEET_ID=your-sheet-id
```

```bash
python3 habits.py    # prints a text calendar
python3 render.py    # creates dashboard.png
```

### 3. Publish the image every night

1. Push the code to a GitHub repository.
2. In **Settings → Secrets and variables → Actions**, add a secret named `SHEET_ID`.
3. In **Settings → Pages**, set the source to **GitHub Actions**.
4. In the **Actions** tab, run **Render dashboard** once to test it.

The image is then available at `https://<username>.github.io/<repository>/dashboard.png`. **It is public.**

The workflow runs at 23:10 UTC, just after midnight in Berlin. For another time zone, change both `TZ` and `cron` in `render.yml`. Cron times are always in UTC.

### 4. Jailbreak the Kindle

> **Warning:** this can permanently damage a Kindle. These steps worked on one Kindle 4 non-touch (D01100) with firmware 4.1.4. Read the [MobileRead wiki](https://wiki.mobileread.com/wiki/Kindle4NTHacking) first, back up your books, and charge the Kindle fully.

Keep airplane mode on during this part. Packages come from the [MobileRead Snapshots thread](https://www.mobileread.com/forums/showthread.php?t=225030) unless noted.

1. **Jailbreak** (`kindle-k4-jailbreak-1.8.N`)
   - Copy `data.tar.gz`, `ENABLE_DIAGS` and `diagnostic_logs` to the top level of the Kindle drive. Don't unpack `data.tar.gz`.
   - Eject, then choose **Menu → Settings → Menu → Restart**.
   - In the diagnostics menu, choose **D) Exit, Reboot or Disable Diags**, **R) Reboot System**, then **Q) To continue**. "FW LEFT" means press left on the 5-way pad.
   - A book called "You are Jailbroken" appears when it has worked.
2. **MKK** (`Update_mkk-20141129-k4-ALL_install.bin`)
   - Copy it to the top level of the Kindle drive and eject.
   - Choose **Menu → Settings → Menu → Update Your Kindle**.
3. **Newer keystore** (`Update_mkk-20250419-k4-ALL_keystore-install.bin`, from [this post](https://www.mobileread.com/forums/showpost.php?p=4506164))
   - Install it the same way, after MKK.
   - Without it, KUAL says "This item is not signed by an authorized developer".
4. **KUAL** (`KUAL-KDK-1.0.azw2`)
   - Copy it to the `documents` folder and open it like a book. "No extensions found" means it works.

### 5. Install the dashboard on the Kindle

The Kindle's own `curl` is too old for today's HTTPS, so the dashboard brings its own.

1. Copy the `dashboard` folder into a folder called `extensions` on the Kindle drive.
2. Copy `dashboard.png` into `extensions/dashboard/`.
3. Create `extensions/dashboard/bin/` and add two files:
   - `curl` from [static-curl](https://github.com/stunnel/static-curl/releases) (the `linux-armv5-musl` build; 8.24.0 was used here)
   - [`cacert.pem`](https://curl.se/ca/cacert.pem), the list of trusted certificates
4. If you use your own repository, change the address in `dashboard.sh` and `test.sh`.
5. On a Mac, remove the hidden files it adds:

   ```bash
   find /Volumes/Kindle/extensions -name '._*' -delete
   ```

## Using it

**Start:** turn airplane mode off, open KUAL and choose **Start dashboard**. Plug the Kindle into a wall charger, not a computer.

**Go back to reading:** hold the power switch for 15 to 20 seconds to restart the Kindle. The dashboard doesn't start again by itself.

**See the log:** after restarting, connect the Kindle to a computer and open `extensions/dashboard/dashboard.log`. It records each hourly check and the battery level.

## Problems we solved

| Problem | Cause | Fix |
|---|---|---|
| Future days showed as 0% in January | Filtered rows kept their old row numbers | `reset_index(drop=True)` |
| "Not signed by an authorized developer" | KUAL's old certificates expired in April 2025 | Install the newer keystore after MKK |
| Weekday letters were covered | The home screen redrew over the image | Wait 6 seconds before drawing |
| "tlsv1 alert protocol version" | The Kindle's `curl` can't use modern HTTPS | Use a newer static `curl` |

## Good to know

- GitHub can start scheduled runs late. The Kindle checks every hour, so it catches up.
- GitHub pauses schedules in public repositories after 60 days without activity. Turn it back on in the **Actions** tab.
- The Kindle stays awake while the dashboard runs, so it uses much more battery than reading.

## Credits

- [MobileRead](https://www.mobileread.com/) community, especially NiLuJe, for the jailbreak, MKK and KUAL
- [kindle-dash](https://github.com/pascalw/kindle-dash), whose approach to running a dashboard on a Kindle 4 this follows
- [static-curl](https://github.com/stunnel/static-curl) and the [Inter](https://rsms.me/inter/) typeface
