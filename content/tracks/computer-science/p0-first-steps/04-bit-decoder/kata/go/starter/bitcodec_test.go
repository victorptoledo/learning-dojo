package bitcodec_test

import (
	"bytes"
	"math"
	"testing"

	"dojo/bitcodec"
)

func TestMinusFiveInEightBits(t *testing.T) {
	if bits, err := bitcodec.EncodeTwos(-5, 8); err != nil || bits != "11111011" {
		t.Errorf("EncodeTwos(-5, 8) = %q, %v; want 11111011", bits, err)
	}
	if value, err := bitcodec.DecodeTwos("1111_1011"); err != nil || value != -5 {
		t.Errorf("DecodeTwos(1111_1011) = %d, %v; want -5", value, err)
	}
}

func TestPiAsAFloat(t *testing.T) {
	pi := bitcodec.DecodeF32(0x40490FDB)
	if pi.Sign != 0 || pi.BiasedExponent != 128 || pi.Exponent != 1 || pi.Kind != bitcodec.Normal {
		t.Errorf("DecodeF32(0x40490FDB) = %+v", pi)
	}
	if math.Abs(pi.Value-3.1415927) > 1e-6 {
		t.Errorf("value = %v, want about 3.1415927", pi.Value)
	}
}

func TestTheEuroSignTakesThreeBytes(t *testing.T) {
	if got, err := bitcodec.EncodeUTF8('€'); err != nil || !bytes.Equal(got, []byte{0xE2, 0x82, 0xAC}) {
		t.Errorf("EncodeUTF8('€') = % x, %v; want e2 82 ac", got, err)
	}
}
