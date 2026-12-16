# LBuild

A thin shim over pyldraw3


Regenerate model automatically when source file is edited:

```
uvx watchfiles "uv run boxer_engine.py" --filter python .
```


For code completion, softlink the pyldraw library to inside the venv.

```
ln -s ~/.local/share/pyldraw3/generated/library .venv/lib/python3.14/site-packages/ldraw/library
```
