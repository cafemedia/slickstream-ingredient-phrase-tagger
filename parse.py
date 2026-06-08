#!/usr/bin/env python3
from __future__ import print_function

import sys
import os
import tempfile
import subprocess

from ingredient_phrase_tagger import kdutils

tmpfd, tmppath = tempfile.mkstemp()
try:
    with os.fdopen(tmpfd, 'w') as tmpFile:
        tmpFile.write(kdutils.export_data(sys.stdin.readlines()))

    modelFilename = os.path.join(os.path.dirname(__file__), "ingr-model4.crfmodel")
    convertScript = os.path.join(os.path.dirname(__file__), "convert-to-json.py")
    crfOutput = subprocess.check_output(
        ["crf_test", "-v", "1", "-m", modelFilename, tmppath]
    )
    subprocess.run([sys.executable, convertScript], input=crfOutput, check=True)
finally:
    os.unlink(tmppath)
