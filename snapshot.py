"""Generate a non-bootable comparison template from a private EFI archive."""
import hashlib, plistlib, sys, zipfile
from pathlib import Path
with zipfile.ZipFile(sys.argv[1]) as z:
    config = 'EFI/BOOT/config.plist'
    p = plistlib.loads(z.read(config))
    for key in ('MLB','ROM','SystemSerialNumber','SystemUUID'):
        p['PlatformInfo']['Generic'].pop(key,None)
    for key in ('PasswordHash','PasswordSalt','ApECID'):
        p['Misc']['Security'].pop(key,None)
    for d in p['NVRAM']['Add'].values():
        d.pop('bluetoothInternalControllerInfo',None)
    assert z.read('EFI/BOOT/BOOTx64.efi') == z.read('EFI/BOOT/OpenCore.efi')
    for k in p['Kernel']['Add']:
        if k['Enabled']:
            z.getinfo('EFI/BOOT/Kexts/'+k['BundlePath']+'/'+k['PlistPath'])
    Path('config.example.plist').write_bytes(plistlib.dumps(p))
    with open('files.sha256','w') as out:
        for name in sorted(z.namelist()):
            if name != config and not name.endswith('/'):
                print(hashlib.sha256(z.read(name)).hexdigest(),name,sep='  ',file=out)
