# The Residency app (iPhone + Mac)

A SwiftUI app that runs The Residency full screen. It loads the live game from
https://ilsogno1994.github.io/the-residency/, so every update to the site shows up in the app with no new build.

What the app adds over the website:
- Full screen, no browser bars, the screen stays on during a set (iPhone)
- Camera and mic allowed for the game automatically after the first system prompt
- Downloads (full sets, highlight clips) go to Downloads on Mac, and on iPhone open the share sheet so you can save them to Photos or post them
- Links like YouTube and job listings open in your browser

## Run it

1. Install **Xcode** from the Mac App Store.
2. Install **XcodeGen** in Terminal: `brew install xcodegen` (needs Homebrew from https://brew.sh).
3. Get the code and make the project:
   ```
   git clone https://github.com/ilsogno1994/the-residency
   cd the-residency/app
   xcodegen
   open TheResidency.xcodeproj
   ```
4. **Mac:** pick the `TheResidency-Mac` scheme at the top and press Run (⌘R).
5. **iPhone:** plug your iPhone in, pick the `TheResidency-iPhone` scheme and your phone, then in the target's
   Signing & Capabilities tab choose your Apple ID as the Team. Press Run. The first time, on the phone go to
   Settings > General > VPN & Device Management and trust your developer account.

Putting it on the App Store needs a paid Apple Developer Program membership.

## Notes
- Web MIDI isn't available inside Apple's web view, so controller detection in the Academy is web-only for now.
  Audio in from your mixer or interface works.
- Bundle ID: `com.ilsogno1994.theresidency` (change it in `project.yml` if you want another).
