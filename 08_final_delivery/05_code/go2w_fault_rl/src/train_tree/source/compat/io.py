"""Pickle output compatibility for the removed Isaac Lab 1.x helper."""
import pathlib,pickle

def dump_pickle(filename,data):
    path=pathlib.Path(filename)
    if path.suffix != '.pkl': path=pathlib.Path(str(path)+'.pkl')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('wb') as stream:
        pickle.dump(data,stream,protocol=pickle.HIGHEST_PROTOCOL)
