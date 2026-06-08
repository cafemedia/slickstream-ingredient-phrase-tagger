#!/usr/bin/env python3
from __future__ import print_function

import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from ingredient_phrase_tagger import kdutils as utils

if len(sys.argv) < 2:
    sys.stderr.write("Usage: make-data.py FILENAME")
    sys.exit(1)

print(json.dumps(utils.import_data(open(sys.argv[1])), indent=4))
