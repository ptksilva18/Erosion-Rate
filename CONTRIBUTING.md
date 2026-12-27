# Taking part

Reports and changes are welcome, in English, Portuguese or Spanish.

## Report a problem

Open an [issue](https://github.com/ptksilva18/Erosion-Rate/issues) with:

- the version (**Help → About**) and the operating system;
- what you did, what you expected and what came out, with the text of the **Messages** panel;
- the project file (`.json`), when it can be public.

A number that looks wrong is the most useful report of all: say which one, and what you compared it with.

**Everything in an issue is public.** Do not attach the recommended practice, a page or a figure of it, or any other licensed document. Do not attach data of a
real well, line or company without permission: change the values, or describe the case without them.

## Send a measured case

A measured erosion case helps more than any opinion about a model. It needs a source that can be cited, and the data to repeat it: the geometry, the fluids and
their velocities, the sand (size and rate), the material, and the measured loss with its uncertainty. A case never adjusts a coefficient of the program: it goes into the
comparison, whatever it shows.

## Send a change

- Talk about it in an issue first, when it changes a result.
- Every equation cites where it comes from. No factor is adjusted to make a test pass.
- The texts of the screen live in `idiomas/`, always in the three languages.
- The code, its comments and the notes of the project are in Portuguese. [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md) says where each piece goes, and
  [`CLAUDE.md`](CLAUDE.md), the conventions.
- Run the tests before you open the pull request, and say what the last line gave:

  ```bash
  python scripts/roda_suite.py completo --saida arquivos/vigia/manual
  python scripts/catraca.py verificar
  ```

By sending a change, you agree that it is distributed under the licence of the program, the GNU General Public License, version 3 or later.
