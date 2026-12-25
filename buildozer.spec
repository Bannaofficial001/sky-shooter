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
android.api = 34
android.minapi = 21
android.ndk = 25b
android.ndk_api = 21
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True
android.accept_sdk_license = True
android.skip_update = True
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1

