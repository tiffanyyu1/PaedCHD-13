"""
Align the ImageCHD CT images with the PaedCHD-13 masks.

Some ImageCHD CT files carry incorrect voxel spacing in their headers, so the images look distorted and
do not line up with the PaedCHD-13 masks. The PaedCHD-13 masks carry the correct spacing. This script
copies the geometry (spacing, origin and direction) of each mask onto the matching CT image and saves
the corrected CT. The voxel data are not changed.

Usage:
    python fix_spacing.py --ct_dir <ImageCHD CT folder> --mask_dir <PaedCHD-13 mask folder> --out_dir <output folder>

CT files are matched to masks by the ImageCHD case number in the file name (e.g. 1001).
Output: <out_dir>/ImageCHD_<ID>_image.mha for every PaedCHD-13 case found.
Requires: SimpleITK (pip install SimpleITK)
"""
import argparse
import re
from pathlib import Path

import SimpleITK as sitk

EXTENSIONS = ('.nii.gz', '.nii', '.mha', '.mhd', '.nrrd')


def case_number(name):
    m = re.search(r'(?<!\d)(1\d{3})(?!\d)', name)
    return int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--ct_dir', required=True, help='folder with the ImageCHD CT images')
    ap.add_argument('--mask_dir', required=True, help='folder with the PaedCHD13_<ID>_label.mha masks')
    ap.add_argument('--out_dir', required=True, help='folder for the corrected CT images')
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cts = {}
    for p in Path(args.ct_dir).rglob('*'):
        if p.name.lower().endswith(EXTENSIONS) and 'label' not in p.name.lower():
            num = case_number(p.name)
            if num is not None:
                cts.setdefault(num, p)

    masks = sorted(Path(args.mask_dir).glob('PaedCHD13_*_label.mha'))
    if not masks:
        raise SystemExit(f'No PaedCHD13_<ID>_label.mha files found in {args.mask_dir}')

    done, problems = 0, []
    for mpath in masks:
        num = case_number(mpath.name)
        if num not in cts:
            problems.append(f'{num}: no CT image found in {args.ct_dir}')
            continue
        mask = sitk.ReadImage(str(mpath))
        ct = sitk.ReadImage(str(cts[num]))
        if ct.GetSize() != mask.GetSize():
            problems.append(f'{num}: CT size {ct.GetSize()} does not match mask size {mask.GetSize()}')
            continue
        old = ct.GetSpacing()
        for key in ct.GetMetaDataKeys():          # drop format-specific header fields (e.g. NIfTI)
            ct.EraseMetaData(key)
        ct.SetSpacing(mask.GetSpacing())
        ct.SetOrigin(mask.GetOrigin())
        ct.SetDirection(mask.GetDirection())
        sitk.WriteImage(ct, str(out_dir / f'ImageCHD_{num}_image.mha'), useCompression=True)
        changed = any(abs(a - b) > 1e-4 for a, b in zip(old, mask.GetSpacing()))
        print(f'{num}: spacing {tuple(round(s, 4) for s in old)} -> '
              f'{tuple(round(s, 4) for s in mask.GetSpacing())}{"  (corrected)" if changed else ""}')
        done += 1

    print(f'\n{done} of {len(masks)} CT images written to {out_dir}')
    if problems:
        print('Not processed:\n  ' + '\n  '.join(problems))


if __name__ == '__main__':
    main()
