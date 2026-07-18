# -*- mode: python ; coding: utf-8 -*-

import os
import sys

block_cipher = None

workspace_root = os.path.abspath(os.path.dirname(SPEC))

datas = [
    (os.path.join(workspace_root, 'dist'), 'dist'),
    (os.path.join(workspace_root, 'backend'), 'backend')
]

a = Analysis(
    [os.path.join(workspace_root, 'bundle_app.py')],
    pathex=[workspace_root],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'uvicorn',
        'fastapi',
        'pydantic',
        'torch',
        'torchvision',
        'cv2',
        'PIL',
        'scipy',
        'onnxruntime'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ClearCut Local Executable',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=True,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ClearCut Local'
)

app = BUNDLE(
    coll,
    name='ClearCut Local.app',
    icon=None,
    bundle_identifier='com.clearcut.local',
    info_plist={
        'NSHighResolutionCapable': 'True',
        'LSBackgroundOnly': 'False'
    }
)
