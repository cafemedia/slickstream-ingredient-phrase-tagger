# CRF Ingredient Phrase Tagger

This repo contains scripts to extract the Quantity, Unit, Name, and Comments
from unstructured ingredient phrases. We use it on [Cooking][nytc] to format
incoming recipes. Given the following input:

    1 pound carrots, young ones if possible
    Kosher salt, to taste
    2 tablespoons sherry vinegar
    2 tablespoons honey
    2 tablespoons extra-virgin olive oil
    1 medium-size shallot, peeled and finely diced
    1/2 teaspoon fresh thyme leaves, finely chopped
    Black pepper, to taste

Our tool produces something like:

    {
        "qty":     "1",
        "unit":    "pound"
        "name":    "carrots",
        "other":   ",",
        "comment": "young ones if possible",
        "input":   "1 pound carrots, young ones if possible",
        "display": "<span class='qty'>1</span><span class='unit'>pound</span><span class='name'>carrots</span><span class='other'>,</span><span class='comment'>young ones if possible</span>",
    }

We use a conditional random field model (CRF) to extract tags from labelled
training data, which was tagged by human news assistants. We wrote about our
approach [on the New York Times Open blog][openblog]. More information about
CRFs can be found [here][crf_tut].

On a 2012 Macbook Pro, training the model takes roughly 30 minutes for 130k
examples using the [CRF++][crfpp] library.


## Development

On OSX with Python 3.11+:

    brew install crf++
    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -e .


## Quick Start

The most common usage is to train the model with a subset of our data, test the
model against a different subset, then visualize the results. We provide a shell
script to do this, at:

    ./roundtrip.sh

You can edit this script to specify the size of your training and testing set.
The default is 20k training examples and 2k test examples.


## Slickstream Production Model

This fork also contains the Slickstream ingredient-name model used by
`slickstream-services`. The active production artifact is
`ingr-model4.crfmodel`; it is copied byte-for-byte into
`slickstream-services/packages/ingredient-processor/ingr-model4.crfmodel`, where
the ingredient processor runs it with `crf_test`.

The production model was trained from the committed `ingr-model4-gen.csv` source
data via `kd-roundtrip.sh`:

    TRAIN_OFFSET=0
    COUNT_TRAIN=72000
    TEST_OFFSET=72000
    COUNT_TEST=10000

    bin/generate_data --data-path=ingr-model4-gen.csv --count=$COUNT_TRAIN --offset=$TRAIN_OFFSET > tmp/train4_file
    bin/generate_data --data-path=ingr-model4-gen.csv --count=$COUNT_TEST --offset=$TEST_OFFSET > tmp/test4_file
    crf_learn -c 1 template_file tmp/train4_file ingr-model4.crfmodel

`ingr-model4-gen.csv` is not CRF-ready output. It is the curated source CSV fed
to `bin/generate_data`. It contains only `index`, `input`, and `name`, which
intentionally limits the generated labels to:

    B-NAME
    I-NAME
    OTHER

This is why `ingr-model4.crfmodel` predicts ingredient names only, rather than
the original NYT model's quantity, unit, name, and comment tags.

The `ingr-model4-gen.csv` file itself appears to be a curated training set, not
the direct output of a checked-in script. Its row indexes are synthetic and
sequential. Most rows are derived from the NYT snapshot, some rows are cleaned
variants with parentheticals or notes removed, and many rows have corrected
`name` values. The exact one-off process that produced this CSV is not preserved
in this repository. A classic archaeology problem, except the pottery is CSV.

Only models 2, 3, and 4 are present in this repository and in the corresponding
`slickstream-services` history. There is no known `ingr-model5` artifact, branch,
or tag.


## Usage

### Training

To train the model, we must first convert our input data into a format which
`crf_learn` can accept:

    bin/generate_data --data-path=input.csv --count=1000 --offset=0 > tmp/train_file

The `count` argument specifies the number of training examples (i.e. ingredient
lines) to read, and `offset` specifies which line to start with. There are
roughly 180k examples in our snapshot of the New York Times cooking database
(which we include in this repo), so it is useful to run against a subset.

The output of this step looks something like:

    1            I1      L8      NoCAP  NoPAREN  B-QTY
    cup          I2      L8      NoCAP  NoPAREN  B-UNIT
    white        I3      L8      NoCAP  NoPAREN  B-NAME
    wine         I4      L8      NoCAP  NoPAREN  I-NAME

    1/2          I1      L4      NoCAP  NoPAREN  B-QTY
    cup          I2      L4      NoCAP  NoPAREN  B-UNIT
    sugar        I3      L4      NoCAP  NoPAREN  B-NAME

    2            I1      L8      NoCAP  NoPAREN  B-QTY
    tablespoons  I2      L8      NoCAP  NoPAREN  B-UNIT
    dry          I3      L8      NoCAP  NoPAREN  B-NAME
    white        I4      L8      NoCAP  NoPAREN  I-NAME
    wine         I5      L8      NoCAP  NoPAREN  I-NAME

Next, we pass this file to `crf_learn`, to generate a model file:

    crf_learn template_file tmp/train_file tmp/model_file


### Testing

To use the committed Slickstream production model to tag your own arbitrary
ingredient lines (stored here in `input.txt`), run:

    python3 parse.py < input.txt

This returns JSON directly. The production model is `ingr-model4.crfmodel`, and
it predicts ingredient names only. Its output uses `name` and `other` fields,
rather than the original NYT model's full quantity/unit/name/comment tag set.

If you need the intermediate CRF++ output, use the two-step helper flow:

    python3 bin/parse-ingredients.py input.txt > results.txt

Then convert the CRF++ output into JSON:

    python3 bin/convert-to-json.py results.txt > results.json

See the top of this README for an example of the original NYT tag output.


## Authors

* [Erica Greene][eg]
* [Adam Mckaig][am]


## License

[Apache 2.0][license].


[nytc]:     http://cooking.nytimes.com
[crf_tut]:  http://people.cs.umass.edu/~mccallum/papers/crf-tutorial.pdf
[crfpp]:    https://taku910.github.io/crfpp/
[openblog]: http://open.blogs.nytimes.com/2015/04/09/extracting-structured-data-from-recipes-using-conditional-random-fields/?_r=0
[eg]:       mailto:ericagreene@gmail.com
[am]:       http://github.com/adammck
[license]:  https://github.com/NYTimes/ingredient-phrase-tagger/blob/master/LICENSE.md
