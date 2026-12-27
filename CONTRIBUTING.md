# Taking part

You take part by telling what is wrong, in English, Portuguese or Spanish. The reports are gathered in the [issues](https://github.com/ptksilva18/Erosion-Rate/issues),
and what is confirmed is corrected in a future revision of the program.

*Em português: conte o que está errado pelo [formulário](https://github.com/ptksilva18/Erosion-Rate/issues/new/choose), que existe também em português. As
alterações neste repositório são feitas só pelo autor, nas revisões do programa.*

## Report a bug

Fill in the [form](https://github.com/ptksilva18/Erosion-Rate/issues/new/choose). It asks for:

- the version (**Help → About**) and the operating system;
- what you did, what you expected and what came out, with the text of the **Messages** panel;
- the project file (`.json`), when it can be public.

A number that looks wrong is the most useful report of all: say which one, and what you compared it with.

**Everything in an issue is public.** Do not attach the recommended practice, a page or a figure of it, or any other licensed document. Do not attach data of a
real well, line or company without permission: change the values, or describe the case without them.

## Send a measured case

A measured erosion case helps more than any opinion about a model. Use the same form, with **Something else**. The case needs a source that can be cited, and the data
to repeat it: the geometry, the fluids and their velocities, the sand (size and rate), the material, and the measured loss with its uncertainty. A case never adjusts a
coefficient of the program: it goes into the comparison, whatever it shows.

## Changes to the code

Only the author changes this repository, and pull requests from others are not accepted. Every number of the program goes through the same checks before a revision, and one
person answers for them. If you know how to fix a bug, describe the fix in the report.

The licence, the GNU General Public License, version 3 or later, still gives you the right to study the program, change your own copy and distribute it under the same
licence, with its source code. For that:

- [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md) says where each piece goes, and [`CLAUDE.md`](CLAUDE.md), the conventions. The code, its comments and the notes of the
  project are in Portuguese.
- These commands run the tests and check that no number changed by accident:

  ```bash
  python scripts/roda_suite.py completo --saida arquivos/vigia/manual
  python scripts/catraca.py verificar
  ```
