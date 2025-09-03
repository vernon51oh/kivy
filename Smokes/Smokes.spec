# -*- mode: python ; coding: utf-8 -*-
import shutil
import os

block_cipher = None


a = Analysis(
    ['main.py','functions.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('C:\\Users\\dcooper\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\site-packages\\kivymd\\fonts', 'kivymd/fonts'),
        ('C:\\Users\\dcooper\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\site-packages\\kivymd\\images', 'kivymd/images'),
        ('version_info.txt', '.'), ('smokes_48x48.ico', '.'),('smokes_64X64.png','.')
    ],
    hiddenimports=[
        'kivy', 'kivymd', 'kivymd.icon_definitions', 'kivymd.icon_definitions.md_icons', 
        'kivymd.uix', 'kivymd.uix.button', 'kivymd.uix.label', 'kivymd.uix.floatlayout',
        'kivymd.uix.textfield', 'kivymd.uix.toolbar', 'kivymd.uix.gridlayout', 
        'kivymd.uix.selectioncontrol', 'kivymd.uix.spinner', 'kivymd.theming',
        'kivymd.app', 'kivymd.material_resources', 
        'pyotp', 'pyotp.hotp', 'pyotp.totp', 'pyotp.otp', 'pyotp.utils',
        'pyodbc', 'configparser', 'decimal', 'uuid', 'ctypes.util',
        'pkg_resources.py2_warn', 'pkg_resources.markers',
        'cryptography', 'cryptography.fernet', 'cryptography.hazmat',
        'cryptography.hazmat.primitives', 'cryptography.hazmat.backends',
        'cryptography.hazmat.backends.openssl',
        'hashlib', 'hmac', 'base64', 'struct', 'time', 'binascii',
        'kivy.core.window.window_sdl2', 'kivy.core.text.text_pil', 'kivy.core.image.img_pil', 
        'kivy.graphics.opengl', 'kivy.graphics.opengl_utils'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    
    exclude_binaries=True,
    name='Smokes',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt',
    manifest=None,
    icon='smokes_48x48.ico',  
    
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Smokes',
)

# Post-build file copying
def copy_root_files():
    """Copy specific files to the root directory of the distribution"""
    root_files = [
        'smokes.ini',
        'changes.txt', 
        'InstallSmokes.ps1',
        'Install.bat',
        'readme.txt'
    ]
    
    dist_dir = os.path.join('dist', 'Smokes')
    
    for file in root_files:
        if os.path.exists(file):
            dest_path = os.path.join(dist_dir, file)
            try:
                shutil.copy2(file, dest_path)
                print(f"✓ Copied {file} to root directory")
            except Exception as e:
                print(f"✗ Error copying {file}: {e}")
        else:
            print(f"⚠ Warning: {file} not found in source directory")

# Execute the file copying
copy_root_files()
