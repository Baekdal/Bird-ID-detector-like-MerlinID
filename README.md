The Merlin Bird ID is great, but it has one major flaw. When it's recording audio to detect birds, it stores that file. This creates a privacy problem because it means it's also recording everything else, including you.

This Python script solves that by streaming the audio instead. The audio is thus never saved, but you still get to know the birds.

The way it technically works is that it records 3 seconds of audio every second (creating an overlap to make sure every bird sound is detected), analyzes it, and then immediately deletes the file.

The detection system uses BirdNet, which is the exact same system that the Merlin Bird ID app uses. So, you get the same level of detection. And at the start of the script, it will detect all the sound devices connected to your computer, and then ask you which one to use for sound input (aka your preferred microphone).
