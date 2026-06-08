#!/usr/bin/env python3
from __future__ import print_function

import os
import sys
import tempfile
import subprocess

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from ingredient_phrase_tagger import kdutils


if len(sys.argv) < 2:
    sys.stderr.write('Usage: parse-ingredients.py FILENAME')
    sys.exit(1)

filename = str(sys.argv[1])
tmpfd, tmpFile = tempfile.mkstemp()
try:
    with open(filename) as infile, os.fdopen(tmpfd, 'w') as outfile:
        outfile.write(kdutils.export_data(infile.readlines()))

    modelFilename = os.path.join(os.path.dirname(__file__), "../ingr-model4.crfmodel")
    subprocess.check_call(["crf_test", "-v", "1", "-m", modelFilename, tmpFile])
finally:
    os.unlink(tmpFile)
