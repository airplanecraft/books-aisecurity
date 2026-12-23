# Chapter 1 command index

Use one block at a time from the directory containing lab.py.
Use your Python 3.12 command in place of python. The Windows py launcher is optional.
The chapter tells you when to edit files and when a check should fail.
Start once. Choose the standalone start or the handoff, never both.
Replace sample run numbers with the numbers from your own session.
Use a separate trusted copy for import and retest.

## Start here for an independent run

```sh
python lab.py 01 start
python lab.py 01 demo
```

## Section 1.2

```sh
cd "path to the unpacked folder"
```

```sh
py -3.12 --version
```

```sh
python3.12 --version
```

```sh
uv --version
```

```sh
uv python install 3.12
```

```sh
uv python find 3.12
```

```sh
python lab.py check
python lab.py 01 start
python lab.py 01 demo
```

```sh
python lab.py 01 inspect
```

```sh
python lab.py 01 inspect --run 001
```

## Section 1.3

```sh
python lab.py 01 vary
```

## Section 1.4

```sh
python lab.py 01 solo
```

```sh
python lab.py 01 solo --variant
```
