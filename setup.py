#!/usr/bin/env python3

from setuptools import setup, find_packages

import ingredient_phrase_tagger


requires = ['Unidecode==1.4.0', 'pandas==3.0.3']

setup(
    name='ingredient_phrase_tagger',
    version='0.0.0.dev0',
    description='Extract structured data from ingredient phrases using conditional random fields',
    author='The New York Times Company',
    author_email='',
    license='Apache 2.0',
    install_requires=requires,
    python_requires='>=3.11',
    packages=find_packages(),
    package_dir={'ingredient_phrase_tagger': 'ingredient_phrase_tagger'},
)
