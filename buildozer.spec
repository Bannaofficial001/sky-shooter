[app]
title = Sky Shooter
package.name = skyshooter
package.domain = org.vanguard
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt
version = 1.0
requirements = python3,pygame
orientation = landscape
fullscreen = 1

android.permissions = INTERNET
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
