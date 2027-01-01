using Xunit;

namespace Dojo.Tests;

public class QuorumStoreTests
{
    [Fact]
    public void A_value_written_with_a_quorum_can_be_read()
    {
        var store = new QuorumStore([new Replica("r0"), new Replica("r1"), new Replica("r2")], 2, 2);
        Assert.True(store.Overlapping);
        store.Put("cart:1", "book");
        Assert.Equal("book", store.Get("cart:1"));
    }
}
