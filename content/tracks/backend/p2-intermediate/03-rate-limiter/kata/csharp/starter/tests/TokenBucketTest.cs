using Xunit;

namespace Dojo.Tests;

public class TokenBucketTest
{
    [Fact]
    public void TwoTokensThenARefusal()
    {
        var bucket = new TokenBucket(2, 1, TimeSpan.FromMinutes(1), TimeProvider.System);
        Assert.True(bucket.TryAcquire());
        Assert.True(bucket.TryAcquire());
        Assert.False(bucket.TryAcquire());
    }
}
