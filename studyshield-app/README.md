# StudyShield: my study app for Android

StudyShield keeps me studying for my exam:

- **Blocks YouTube Shorts and Instagram Reels** inside the real YouTube and Instagram apps (and in browsers).
- **Blocks adult websites and searches** in browsers. This cannot be switched off from the app.
- **Motivates me all day**: exam countdown, quotes (English + Hinglish), a focus timer, today's goal,
  a streak, my 3 must-dos and an hourly reminder.

## Install it on my phone

1. On the phone, open the repository on GitHub → **Releases** → **StudyShield app (latest)** → tap **StudyShield.apk**.
2. Open the downloaded file. Android asks to allow installing from your browser: allow it, then tap **Install**.
3. Open StudyShield → tap **Turn on blocking** → **Installed apps** (or **Downloaded apps**) → **StudyShield** → switch it on.
   - If Android says *"Restricted setting"*: go to **Settings → Apps → StudyShield**, tap **⋮** (top right) →
     **Allow restricted settings**, then try again. Android does this for every app installed outside the Play Store.
4. Allow notifications when asked (for the timer and the hourly motivation).
5. Optional but strong: set **Private DNS** to `family.cloudflare-dns.com` (the app shows how). That blocks adult
   sites in *every* app, not only browsers.

A new version installs over the old one and keeps my progress.

## How the app works: a map of the code

An Android app is made of **screens** (Activities), **background helpers** (Services and Receivers),
**layouts** (XML files that say what a screen looks like) and the **manifest** (the app's ID card).

| File | What it does |
|---|---|
| `app/src/main/AndroidManifest.xml` | The ID card: lists every screen, the blocker service and the permissions. |
| `app/src/main/res/layout/*.xml` | What each screen looks like (dashboard, blocked screen, settings). |
| `app/src/main/res/values/*.xml` | Colours, text and the dark theme. |
| `MainActivity.kt` | The dashboard: countdown, quote, timer, today's hours, streak, tasks, week chart. |
| `ShieldService.kt` | **The blocker.** It is an *accessibility service*: Android tells it when the screen changes in YouTube, Instagram or a browser. If it sees the Shorts or Reels player, or a bad web address, it presses Back and opens the blocked screen. |
| `Blocklist.kt` | The list of adult sites and search words, and the check `check(address)`. Add sites here. |
| `BlockedActivity.kt` | The motivation screen you see instead of the blocked thing. |
| `Timer.kt` | The focus timer. It saves the end time and sets an alarm, so it keeps running when the app is closed. |
| `Notifs.kt` | Notifications: "session done", "break over", and the hourly motivation reminder. |
| `Store.kt` | Everything the app remembers (settings, study minutes, tasks), saved on the phone only. |
| `Quotes.kt` | The motivation lines. Add your own here! |
| `WeekChartView.kt` | Draws the 7-day bar chart. |
| `SettingsActivity.kt` | Settings: name, exam, date, daily goal, timer length, blocking switches. |

### How does it find Shorts inside the YouTube app?

Every part of an app's screen has an internal name (a *view ID*). The Shorts player in YouTube has names like
`reel_recycler` and `reel_watch_player`; the Reels player in Instagram has names like `clips_viewer_view_pager`.
`ShieldService` asks Android "is a view with this name on screen?". If yes, it blocks.
When YouTube or Instagram update their app, these names can change. If Shorts or Reels stop being blocked,
the names in `ShieldService.kt` need updating.

### Why can't I just switch it off?

- Turning Shorts/Reels blocking off, or pausing it, needs you to type *"I am choosing reels over my dream"*.
  Pausing lasts 15 minutes, then it switches back on by itself.
- Adult-site blocking has no off switch in the app.
- Honest limit: you can still turn the accessibility service off or uninstall the app in Android settings.
  StudyShield is a strong speed bump, not a prison.

## How the app gets built

This computer doesn't have Android's build tools, so GitHub builds the app:
`.github/workflows/studyshield-app.yml` runs every time a file in `studyshield-app/` changes.
It compiles the code with Gradle and puts `StudyShield.apk` on the release page.
You can watch it in the repository's **Actions** tab.

`app/studyshield.keystore` is the app's signing key. Android only installs an update if it is signed with the
same key, so it is kept here. It's a personal app, so it's fine for this key to be public.

## Ideas for next versions

- A home-screen widget with the countdown
- Daily MCQ of the day on the dashboard
- Block other apps during focus sessions
