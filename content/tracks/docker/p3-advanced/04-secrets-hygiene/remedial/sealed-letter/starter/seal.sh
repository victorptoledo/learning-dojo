#!/bin/sh
# Writes letter.seal: a checksum of the key and the letter.
cat seal.key letter.txt | sha256sum | cut -c1-16 > letter.seal
