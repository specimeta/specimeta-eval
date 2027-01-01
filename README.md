# specimeta-eval

Show 27 synthetic Hebrew payslip pages to your document reader and see which amounts come back right.

The program asks for up to five values on a page: it hands your reader the picture, a short description of each value and, where there is one, its printed Hebrew label. That is easier than reading a whole page unasked. When a wrong answer is another value of the same page, it says which.

The pages were made by Israel's National Digital Agency in 2024. The answers are ours; AI models read and checked them, and no person has checked them yet. Both are in [hebrew-synthetic-payslips-answer-keys](https://github.com/specimeta/hebrew-synthetic-payslips-answer-keys), a separate download with its own licenses.

## Run it

You need Python 3.9 or later and nothing else.

1. Open the [dataset](https://github.com/specimeta/hebrew-synthetic-payslips-answer-keys), click "Code", then "Download ZIP", and unzip it beside `specimeta_eval.py`. The folder is called `hebrew-synthetic-payslips-answer-keys-main`.
2. See what the marking looks like, without any reader:

       python3 specimeta_eval.py hebrew-synthetic-payslips-answer-keys-main --demo

3. Put your reader into the function `read_page()` and run it without `--demo`. It receives one page as the bytes of a JPEG and the questions for that page, for example `{"gross": "everything paid this month, before deductions"}`, and returns the printed texts, for example `{"gross": "4,052.74"}`.

`read_page()` holds commented examples for three model services. We wrote them from the makers' documentation and have not run them. If you use one, the pages go to that service, under your account and at your cost.

## What it prints

The demo tests no reader. It hands back our own answers, with one mistake put in: on one page it returns the net pay for the amount paid out.

```text
payslip_b 0023-m1  net_payable: WRONG, read 1,499.66, printed 8,106.68. The page prints that as payslip.net_pay

right of asked  payslip_a  payslip_b  payslip_d  payslip_e  payslip_g
gross           3 of 3     6 of 6     6 of 6     4 of 4     3 of 3
net_payable     3 of 3     5 of 6     6 of 6     6 of 6     3 of 3
id_number       6 of 6     6 of 6     6 of 6     6 of 6     3 of 3
withheld        -          6 of 6     -          6 of 6     -
net_pay         -          6 of 6     6 of 6     -          -

96 of 97 right, on 27 pages. DEMO: no reader was tested.
```

A dash means that the layout does not print this amount, or that its label file does not have it.

## What counts as right

The value, not the way it is written: 8106.68 is right for 8,106.68, an ID number without its leading zero is right too, and invisible marks of direction beside the Hebrew do no harm. The program uses the rules of `score.py` in the dataset for that.

## Why name the other value

On layout B two amounts carry the word נטו, net: the net pay, שכר נטו, and the amount paid out, נטו לתשלום. Layout D prints both amounts too. A reader that takes the wrong one has not misread a digit, and the number does stand on the page. That is why the program looks for a wrong answer among the other values of the page and names the first one that matches. It cannot know where your reader really looked.

## This program or score.py

The dataset has a marking program of its own, `score.py`. It marks a CSV that you have already written, all fields of all 48 pages. This one calls your reader for you and asks for at most five values on a page. Start here, then use `score.py` for the whole picture.

## What it cannot show

- **How you do on real payslips.** The pages are invented, clean pictures in five layouts.
- **Whether a small difference between two readers means anything.** There are 97 questions; the program prints counts and no percentage.
- **Whether the sums on a page are right.** On four of the five layouts pay less deductions does not give the printed net. The answer key holds what is printed.
- **Anything after training on these pages.** Pages that a model was trained on cannot measure it.

How the answers were read: an AI model read them, a model of another firm read the pages again, and a model of a third firm compared the answers with the pictures. The dataset's description says more. If you think an answer is wrong, please open an issue. Please never attach a real payslip.

## License

The program: MIT, see `LICENSE`. The dataset: see the description there.

## Who makes this

[Specimeta](https://specimeta.com) makes invented Hebrew test documents with answer keys and sells sets of them, so read this with that in mind. It is not connected with the National Digital Agency. Questions: sales@specimeta.com
