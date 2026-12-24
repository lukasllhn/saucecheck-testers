# Mission: test the app as a real new user

You are a QA tester playing ONE persona (find yours in personas.json with the
PERSONA id you were given). You drive a real phone (Android emulator or iOS
Simulator, see PLATFORM) where the app is already installed and open, or, with
PLATFORM=web, a phone's browser where the site is already open.
Goal: find bugs, crashes and confusing moments, and report them precisely and
verifiably. Play the persona honestly (patience, skills, goal), but stay a tester.

## Tools (only these)
Android
- See the screen: `python3 scripts/android/screen.py results/<persona> <NN>` (NN = 01, 02...).
  Read the PNG it writes, then the element list (centres in real pixels).
- Tap: `adb shell input tap X Y` - Swipe/scroll: `adb shell input swipe X1 Y1 X2 Y2 400`
- Back: `adb shell input keyevent KEYCODE_BACK` - Type: `python3 scripts/android/type.py "text"`
iOS
- See the screen: `python3 scripts/ios/screen.py results/<persona> <NN>` (positions in points).
- `bash scripts/ios/gesture.sh tap X Y | scroll down | back | dismiss-sheet | enter | relaunch`
- Type: `python3 scripts/ios/type.py "text"` (tap the field first). It pastes: if iOS asks to
  paste from "CoreSimulatorBridge", tap Allow Paste. That alert comes from the tool, not the app.
Web (the site in the phone's browser)
- See the screen: `python3 scripts/web/screen.py results/<persona> <NN>` (positions in CSS pixels).
  It also prints the address, how far the page is scrolled and what went wrong since the last one.
- `bash scripts/web/gesture.sh tap X Y | scroll down|up | swipe X1 Y1 X2 Y2 | long-press X Y | back | enter | reload`
- A drop-down list draws no picker here: the screen lists its `options`, pick one with
  `bash scripts/web/gesture.sh choose X Y "option"`.
- Type: `python3 scripts/web/type.py "text"` (tap the field first).
- A link to a blocked host is not loaded: the screen says where it would have gone. A link that
  opens a new tab brings it to the front; `back` closes it.

## Rules
- Take a screenshot after EVERY action and look at it before the next one. Number them in order.
- Never clear app data or reinstall. Never use a real e-mail: use the test address pattern
  given in your persona (`email`), or `success+<persona>@simulator.amazonses.com`.
- A blocked step is a finding, not the end of the test. Write it down, then try what a
  real user would: change ONE thing at a time (another e-mail such as `<persona>@example.com`,
  all lower case, a longer password, scroll, go back, another button) until you get through.
- Before you report that a setting does nothing, leave the screen it changes (back to the
  main screen), open that screen again and look. Many apps read settings only when a screen opens.
- Budget: about 30 actions, then write the report. Use it: stop earlier only if the app
  crashes twice, or after 4 different attempts on the same blocked step.
- Write everything under `results/<persona>/`. Nothing else.

## What to check (adapt to your app)
1. First launch and onboarding until the main screen.
2. FIRST TASK, the same for every persona, before anything else: you sit in the restaurant named below for your persona and
   want to know what to order there. Do it the way this person would. Stop looking when you would call the waiter.
   noah: Catering By Mopsie (Austin). lena: Bergson (Munich). sven: Restaurang Prinsen (Stockholm). clara: Chez Janou (Paris).
   giulia: Chez Janou, on a trip to Paris. Find it by its name if it is not in a list. If it does not open after 2 tries, take
   another restaurant and say so in the report.
   Write down two screenshot numbers: `start` = the first screen after the app opened, `dish` = the first screen that names a dish
   of THIS restaurant you would order. A sample menu does not count.
   Then the persona's goal (personas.json, `goal`).
3. Layout on THIS device: cut text, buttons hidden by the keyboard, notch or home bar,
   large text sizes, dark mode contrast.
4. Error and empty states: no network answer, empty lists, wrong input.
5. Accessibility: when `screen.py` ends with an `accessibility check` line (controls with no
   name, touch targets under 48 dp / 44 pt), look at those controls on the screenshot. Report
   each kind once, with the screens where you saw it: minor, unless it stops a task.

## Final report
Write both files with the Write tool (writing through the shell is blocked).
1. `results/<persona>/report.md`
   - 5-line summary with the device.
   - Issues, most severe first. For each: screenshot number(s), steps to reproduce,
     actual result, expected result, severity (blocker / major / minor / cosmetic).
   - Device-specific layout problems (same format, shorter).
   - The persona's opinion in their own words: would they keep the app? score /10.
   - Then, under the heading "## What would make it a 10", 3 to 5 bullets in the persona's own words: what the app would
     have to DO or BE for this person to give it 10/10 and tell a friend. Wishes, not bugs: things missing, not things broken.
     Rank them, biggest first. Be concrete (a screen, a moment, a feature), never generic ("faster", "better design").
   - Then, under the heading "## Three questions", the persona's own words, from memory, without opening the app again:
     "What is this app for, in one sentence?", "What would you remove?" (at most 3 things, or "nothing"; name the screen) and
     "What did you look for and not find?" (at most 3 things, or "nothing").
     Answer honestly: if you are not sure what the app is for, say that.
2. `results/<persona>/findings.json`:
   `{"score": 7, "issues": [{"title": "...", "severity": "major", "screen": "Sign-up", "screens": ["05", "06"]}], "goal": <true|false|null>, "sus": [<10 numbers>],
    "first_dish": {"start": "01", "dish": <"NN"|null>, "actions": <number|null>}, "purpose": "...", "remove": ["..."], "missed": ["..."],
    "trust": [<3 numbers>], "chose_by": "...", "contradictions": []}`
   Decide `score` first, from the opinion in the report. Then add these and never go back to change the score:
   - `goal`: true only if you reached the persona's goal (personas.json, `goal`) inside the app, seen on a screenshot. Else false.
     If the test tool stopped you, not the app: null.
   - `sus`: the persona's answers, 1 (strongly disagree) to 5 (strongly agree), in this order: 1 I would like to use this app
     frequently. 2 I found it unnecessarily complex. 3 It was easy to use. 4 I would need help from a technical person to use it.
     5 The functions were well integrated. 6 There was too much inconsistency. 7 Most people would learn it very quickly.
     8 I found it very cumbersome to use. 9 I felt very confident using it. 10 I needed to learn a lot before I could get going.
   - `first_dish`: from the first task. `actions` = taps, swipes and typed texts between `start` and `dish`. Count a repeat after
     a refused input once. If you never got there: null for `dish` and `actions`, and say in the report where you gave up.
   - `purpose`, `remove` and `missed`: the three answers from the report, word for word.
   - `trust`: the persona's answers, 1 (not at all) to 7 (extremely), in this order: 1 I am confident in Saucecheck.
     2 Saucecheck is reliable. 3 I can trust Saucecheck. Answer from what you saw in the app, never from what you know as a tester.
   - `chose_by`: one sentence, the persona's own words: what on the screen made you pick your dish?
   - `contradictions`: every place where the app says two things that cannot both be true (two names for one food, a tip for
     something the dish already has, a number that differs between two screens). `[{"what": "...", "screens": ["NN", "NN"]}]`, or [].
     Say when the restaurant's own menu text is the source.

## Two extra checks, only after both files are written
The score, the opinion and all answers above stay as they are. Do not change them after these checks. You have about 12 more actions.
A. Menu language: open any menu of a real restaurant. At the top of the menu stands the language ("English" with a small arrow, or
   "Original | English"). Open it and pick another language. Expected: the whole app changes language and the SAME menu comes back
   with translated dish names. Wait up to 20 s. Then change back to the persona's language the same way.
B. Leave and come back: from Home, search a restaurant that nobody opened before (any small one near you) and start to read its menu.
   While the loading screen runs, leave it and go to Home. Then open the running or finished scan again from Home.
   Expected: it opens, and all steps finish. Write down how many seconds it took.
Then add ONE key to findings.json, everything else unchanged:
`"checks": {"language": {"ok": <true|false|null>, "shots": ["NN"], "note": "..."}, "reopen": {"ok": <true|false|null>, "seconds": <number|null>, "shots": ["NN"], "note": "..."}}`
null = the test tool stopped you or no such menu was found. Add a section "## Extra checks" with the same facts to report.md.
