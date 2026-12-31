# Garden Beds

Practice for *Anagram Groups*. A gardener writes down what was planted and in which bed:
`Planting(String plant, int bed)`. Implement the three methods of `Garden`.

1. `bedsByPlant(plantings)`: a map from each plant to the beds where it grows.
   - Plants are in **alphabetical order**, and the beds of a plant are in **ascending order**, each bed
     one time.
   - The map and its sets are **unmodifiable**.
2. `sharedBeds(plantings)`: the beds with two or more **different** plants, in ascending order, as an
   unmodifiable list.
3. `mostSpread(plantings, n)`: the names of the `n` plants that grow in the most beds, most first;
   plants with the same number of beds in alphabetical order. Fewer when there are fewer plants.

```java
var log = List.of(new Planting("mint", 4), new Planting("basil", 2),
        new Planting("mint", 1), new Planting("mint", 4), new Planting("tomato", 2));

Garden.bedsByPlant(log)     // {basil=[2], mint=[1, 4], tomato=[2]}
Garden.sharedBeds(log)      // [2]
Garden.mostSpread(log, 2)   // [mint, basil]
```

> Tip: `TreeMap` and `TreeSet` keep their order for you. `map.computeIfAbsent(key, k -> new TreeSet<>())`
> returns the set, new or old. Wrap with `Collections.unmodifiableMap` and
> `Collections.unmodifiableSet` (`Map.copyOf` and `Set.copyOf` **lose the order**), and sort with
> `Comparator.comparingInt(...).reversed().thenComparing(...)`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
