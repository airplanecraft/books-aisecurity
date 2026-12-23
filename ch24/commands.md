# Chapter 24 command index

Use one block at a time from the directory containing lab.py.
Use your Python 3.12 command in place of python. The Windows py launcher is optional.
The chapter tells you when to edit files and when a check should fail.
Start once. Choose the standalone start or the handoff, never both.
Replace sample run numbers with the numbers from your own session.
Use a separate trusted copy for import and retest.

## Start here for an independent run

```sh
python lab.py 24 start
python lab.py 24 demo
```

## Section 24.1

```sh
python lab.py check
python lab.py 23 import
python lab.py 23 retest
python lab.py 24 start --from 23
python lab.py 24 demo
```

```sh
python lab.py 24 start
```

## Section 24.2

```sh
python ch24/compare_previous.py
```

```sh
python lab.py 24 build
```

## Section 24.3

```sh
python lab.py 24 batch
```

```sh
python lab.py 24 resume --run 003
python lab.py 24 verify --run 003
```

```sh
python lab.py 24 vary
```

## Section 24.4

```sh
python lab.py 24 solo
```

```sh
python lab.py 24 export
```

```sh
python lab.py check
```

```sh
python lab.py 24 import
python lab.py 24 retest
```

```sh
python lab.py 24 solo --variant
```
