# -*- mode: python ; coding: utf-8 -*-

block_cipher = None


def get_datas():
    """Inclui arquivos de dados necessários no build."""
    return [
        ("config.json", "."),
    ]


a = Analysis(
    ["launch_configurator.py"],
    pathex=[],
    binaries=[],
    datas=get_datas(),
    hiddenimports=[
        "config_api",
        "configurator_ui.api_client",
        "configurator_ui.main",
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
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="GueirosConfigurator",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    icon=None,
)


