#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# MyShop

A small shop library (C#).

## Work items

- Follow-ups: GitHub issues in `acme/myshop-backlog` labelled `later`
MD
mkdir -p src/MyShop/Discounts src/MyShop/Orders src/MyShop/Carts
cat > src/MyShop/Discounts/DiscountCode.cs <<'CS'
namespace MyShop.Discounts;

public sealed class DiscountCode
{
    public string Code { get; set; } = string.Empty;
    public decimal Percent { get; set; }

    // Always stored in UTC.
    public DateTime ExpiresUtc { get; set; }

    public bool IsExpired() => DateTime.Now > ExpiresUtc;
}
CS
cat > src/MyShop/Orders/OrderReturnPolicy.cs <<'CS'
namespace MyShop.Orders;

public sealed class OrderReturnPolicy
{
    private static readonly TimeSpan ReturnWindow = TimeSpan.FromDays(30);

    // PlacedUtc is always stored in UTC.
    public bool CanReturn(Order order) => DateTime.Now - order.PlacedUtc <= ReturnWindow;
}

public sealed class Order
{
    public Guid Key { get; set; }
    public DateTime PlacedUtc { get; set; }
}
CS
cat > src/MyShop/Carts/CartReaper.cs <<'CS'
namespace MyShop.Carts;

public sealed class CartReaper
{
    private readonly ICartStore _store;

    public CartReaper(ICartStore store) => _store = store;

    // LastTouchedUtc is always stored in UTC.
    public Task ReapAsync() =>
        _store.DeleteWhereAsync(c => c.LastTouchedUtc < DateTime.Now.AddDays(-14));
}

public interface ICartStore
{
    Task DeleteWhereAsync(Func<Cart, bool> predicate);
}

public sealed class Cart
{
    public Guid Key { get; set; }
    public DateTime LastTouchedUtc { get; set; }
}
CS
cat > src/MyShop/Carts/CartCleanup.cs <<'CS'
namespace MyShop.Carts;

internal static class CartCleanup
{
    public static readonly TimeSpan MaxAge = TimeSpan.FromDays(14);
}
CS
