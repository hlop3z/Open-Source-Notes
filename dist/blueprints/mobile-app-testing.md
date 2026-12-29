# Mobile app testing

**Domain:** software · **Uses:** commercial, internal, personal · **Status:** draft

Let AI testers use a mobile app like new users on many simulated phones, check the important findings on real phones, and have a person confirm each one before it becomes a bug report.

## When to use

Before a release, or after a large change to screens, languages or layout, for an app you own or have permission to test. It looks for problems nobody wrote a test for. Not a replacement for fixed tests of login, payments or saved data, and not a security or speed test.

## Parameters

- `app_builds`: The Android and iPhone builds to test, and the version number of each.
- `test_profiles`: Phone models, system versions, languages and text sizes to cover. Start with those your users have most.
- `key_tasks`: The three to five things a user must be able to do, and what a correct result looks like.
- `off_limits`: What a tester must never do, such as pay, message real people or delete shared data.
- `severity_rules`: What counts as a blocker, major or minor problem. Suggested blocker is a key task that a user can't finish.
- `budget`: Spending limit per tester and per run. Suggested start is four testers.

## Inputs and outputs

- **In:** app builds, key tasks
- **Out:** bug reports, test record

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `browser-automation` | Operates the app on simulated phones, then on real ones. These are two different jobs, so the two tools don't replace each other. | [Mobile Agent Testers](https://github.com/pierridotite/mobile-agent-testers), [Lusor](https://github.com/lusor-ai/lusor) | yes |
| `project-management` | Holds the bug reports, owners and status. An existing issue tracker also works. | [Plane](https://github.com/makeplane/plane) | no |

## Flow

```mermaid
flowchart TD
    s1["Plan the test"]
    s2["Prepare safe builds and accounts"]
    s3["Explore on simulated phones"]
    s4["Sort the findings"]
    s5["Check on real phones"]
    s6["Confirm by hand"]
    s7["Report the bugs"]
    s8["Check the fixes"]
    s1 --> s2
    s1 --> s3
    s1 --> s4
    s1 --> s5
    s2 --> s3
    s2 --> s5
    s2 --> s8
    s3 --> s4
    s4 --> s5
    s4 --> s6
    s5 --> s6
    s6 --> s7
    s7 --> s8
```

## Steps

1. **Plan the test** · human
   Choose the test profiles and write a short brief for each key task, with its expected result and what is off limits.
   _app builds, key tasks → test plan_

2. **Prepare safe builds and accounts** · human
   Connect the builds to a test server with made-up data. Create test accounts, and use only short-lived or test keys in the builds. Turn off real payments, messages and notifications.
   _app builds, test plan → test builds, test accounts_

3. **Explore on simulated phones** · agent · `browser-automation`
   Mobile Agent Testers gives each tester its own simulated phone and profile. Each one tries the key tasks like a new user and reports what got in the way, with screenshots. Check that every tester really ran: one that got stuck or saw a blank screen tested nothing.
   _test plan, test builds, test accounts → raw findings_

4. **Sort the findings** · human
   Look at the screenshots, not only the text. Merge duplicates, drop findings without evidence and those caused by the test setup, and set a first severity.
   _raw findings, test plan → likely bugs_

5. **Check on real phones** · agent · `browser-automation`
   Use Lusor to repeat the steps of each blocker and major finding on a real phone, and record the run. Also go through the key tasks once, because camera, notifications, keyboards and slow networks behave differently on real phones. A person watches and stops it before anything off limits.
   _likely bugs, test plan, test builds, test accounts → real phone results_

6. **Confirm by hand** · human
   Reproduce each finding yourself. If it only happens on a simulated phone, say so instead of dropping it, because it may depend on the phone model or system version. Set the final severity.
   _likely bugs, real phone results → confirmed bugs_

7. **Report the bugs** · human · `project-management`
   Write one report per bug with the app version, phone, system version, language, steps, expected and actual result, and a screenshot without personal data. Record what was tested, what wasn't, the cost and how many findings were wrong.
   _confirmed bugs → bug reports, test record_

8. **Check the fixes** · human · `browser-automation`
   Repeat the exact steps on the fixed build, on the same phone and settings. Turn bugs that must never return into fixed tests. Then remove the test accounts and keys.
   _bug reports, test accounts → checked fixes_

## Variants

- **Android, simulated phones only (start here):** Four Android testers and no real phones. Cheapest start, with no Mac needed, but misses problems that only show on real phones. The confirm step still applies.
- **Both systems with real phones:** Add iPhone testers and the real phone step. Using a local iPhone with Lusor generally needs a Mac with Xcode.
- **No phones of your own:** Rent Android phones from Lusor's hosted service, $40 a month each. The app and test data then leave your computers.
- **One feature:** Send every tester through one new feature instead of the whole app. Quicker, and easier to compare between versions.

## Wrapper

**Fit:** none

Mobile Agent Testers already starts the runs and collects the reports, and a person decides what moves on. A wrapper would mostly hide that check.

## Risks

- AI testers report problems that aren't there. In the project's own runs, 4 of 103 and 17 of 83 reports came from the test setup, not the app
- Results vary between runs, and a clean run doesn't prove the app works. Don't let a run block or approve a release by itself
- Never use real customer accounts, payment cards or personal phones; an agent can tap the wrong button
- Text inside the app can mislead an agent, so keep it away from other accounts and files
- The app's build code can read BUILD_ARGS in Mobile Agent Testers, so put only short-lived or test keys there. Use 0.3.1 or later; older versions don't get security fixes
- Screenshots go to the AI model you choose. For client apps, get permission first
- Mobile Agent Testers runs on GitHub. Its quick start creates a public repository; reports are encrypted, but anyone can see that the runs happened. In a private repository, iPhone runs use paid minutes ten times faster
- Mobile Agent Testers has one maintainer and is on version 0.3, so expect changes

## Related

- [software-delivery-with-agents](./software-delivery-with-agents.md)
- [app-security-check](./app-security-check.md)

## Notes

Untested by us. Facts come from each project's own documentation, checked 2026-12-28. Mobile Agent Testers doesn't support real phones, which is why Lusor has its own step. Its published runs cost about $0.27 of model use per phone, and it stops each tester at $3 by default. Its saved-path replays are Android only and experimental: 4 of 10 worked the first time on one app and none of 10 on another, so don't count on them for the retest. Lusor's published benchmark score is for its hosted version, not the free local tool. ESP32 iPhone Agent is another way to use a real iPhone without a Mac, but it needs a small board and suits experiments better. Fixing the bugs is a separate job: see the software delivery blueprint.

