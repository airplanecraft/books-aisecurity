# Chapter 18 command index

Use one block at a time from the directory containing lab.py.
Use your Python 3.12 command in place of python. The Windows py launcher is optional.
The chapter tells you when to edit files and when a check should fail.
Start once. Choose the standalone start or the handoff, never both.
Replace sample run numbers with the numbers from your own session.
Use a separate trusted copy for import and retest.

## Start here for an independent run

```sh
python lab.py 18 start
python lab.py 18 demo
```

## Section 18.1

```sh
python lab.py 18 start --from 17
```

```sh
python lab.py 18 start
```

```sh
python lab.py 18 bridge-cut
```

```sh
python lab.py 18 bridge-retry --run 001
```

```sh
python lab.py 18 bridge-before
```

```sh
python lab.py 18 bridge-paths
```

```sh
python lab.py 18 demo
```

## Section 18.2

```sh
python lab.py 18 build
```

## Section 18.3

```sh
python bench/check.py approved
```

```sh
python bench/check.py pending
```

```sh
python lab.py 18 vary
```

## Section 18.4

```sh
python lab.py 18 solo
```

```sh
python lab.py 18 solo --variant
```
