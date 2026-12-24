"""The developing step lives in ../../light/film.py. This name is kept so that every `import develop` and every script that calls this file goes on working."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'light'))
import film
globals().update({k: v for k, v in vars(film).items() if not k.startswith('__')})
if __name__ == '__main__': film.main(sys.argv[1:])
