# The Sampler

The first lesson said that the model scores every possible next token and a sampler picks
one. Here you build that sampler on a toy vocabulary: softmax with a temperature, greedy
decoding, top-k, top-p (nucleus) sampling, presence and frequency penalties, and seeded
draws. After it, the settings of every model API are no longer magic numbers. Press **Enter**
to create the kata folder and open it.
