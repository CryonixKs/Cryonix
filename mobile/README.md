# Cryonix Mobile

Android adaptation of Cryonix as a floating digital pet and assistant.

## Architecture

- **Android host (Kotlin):** overlay permission, foreground service, lifecycle, microphone permissions, notifications, and Android actions.
- **Visual layer (HTML/CSS/JavaScript):** eye rendering, glitch effects, speech bubbles, themes, and compact interaction panel.
- **Shared behavior concepts:** port personality, dialogue, and behavior rules from the desktop project as platform-independent data and logic. Do not import pygame or Windows-only modules into Android.

## First milestone: visual prototype

Open `prototype/index.html` in a mobile browser. This is a UI prototype, not an installed overlay and not an APK.

## Android milestones

1. Visual prototype: floating eye, speech bubble, expand/collapse, theme switch.
2. Android shell: Kotlin app hosting the visual layer.
3. Overlay service: user-granted “display over other apps” permission and draggable mascot.
4. Assistant foundation: explicit voice activation, speech-to-text, text-to-speech, and safe allowlisted commands.
5. Local memory, settings, and ported personalities.
6. Build and test APK on the Samsung Galaxy A25.

## Important platform limits

Android does not allow an app to silently place itself over other apps. The user must grant overlay permission. Microphone access and background operation also require visible, user-controlled permissions and appropriate Android lifecycle handling. The assistant will not execute arbitrary shell commands.
