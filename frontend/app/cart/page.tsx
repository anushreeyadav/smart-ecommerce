import Link from "next/link";

export default function CartPage() {
  return (
    <main className="min-h-screen bg-gray-50">
      <header className="border-b bg-white shadow-sm">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Smart E-Commerce
            </h1>
            <p className="text-sm text-gray-500">Your cart</p>
          </div>

          <nav className="flex items-center gap-6">
            <Link
              href="/"
              className="text-sm font-medium text-gray-700 hover:text-black"
            >
              Home
            </Link>
            <Link
              href="/products"
              className="text-sm font-medium text-gray-700 hover:text-black"
            >
              Products
            </Link>
            <Link
              href="/cart"
              className="text-sm font-medium text-gray-700 hover:text-black"
            >
              Cart
            </Link>
          </nav>
        </div>
      </header>

      <section className="mx-auto max-w-3xl px-6 py-20">
        <div className="rounded-2xl border bg-white p-10 shadow-sm">
          <h2 className="text-3xl font-bold text-gray-900">Cart Demo Page</h2>
          <p className="mt-3 text-gray-600">
            This assignment demo uses the FastAPI cart endpoints. Please log in
            as the customer account and use Postman or the API flow to add
            items, because the UI checkout flow is not wired yet.
          </p>

          <div className="mt-8 flex gap-3">
            <Link
              href="/products"
              className="rounded-lg bg-black px-4 py-2 text-sm font-medium text-white hover:bg-gray-800"
            >
              Browse Products
            </Link>
          </div>
        </div>
      </section>
    </main>
  );
}
