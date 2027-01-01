using System.Text;
using Xunit;

namespace Dojo.Tests;

public class JwtServiceTest
{
    [Fact]
    public void VerifiesItsOwnTokens()
    {
        var service = new JwtService(Encoding.UTF8.GetBytes("a-secret-of-thirty-two-bytes-or-more"), TimeProvider.System);
        Assert.Equal("ada", service.Verify(service.Issue("ada", ["USER"], TimeSpan.FromMinutes(5))).Subject);
    }
}
