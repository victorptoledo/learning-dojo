# Spreadsheet

The lesson covered six patterns that rarely get a kata of their own: Bridge, Flyweight,
Mediator, Memento, Iterator and Interpreter. A spreadsheet needs all of them at once: formulas
parsed into expression trees that evaluate themselves, ranges walked cell by cell, a sheet that
recalculates dependents in order so cells never talk to each other, snapshots for undo, styles
shared between thousands of cells, and reports whose content and format vary apart. You build
the engine from a small public API, in the language you pick. Press **Enter** to create the
kata folder and open it.
