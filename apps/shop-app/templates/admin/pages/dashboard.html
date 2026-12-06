<x-admin.header></x-admin.header>

@if (session("success"))
    <div class="alert alert-success">{{ session("success") }}</div>
@endif

{{-- Stat Cards --}}
<div class="stat-cards">
    @foreach ($stats as $s)
        <div class="stat-card">
            <div class="stat-label">{{ e($s['label']) }}</div>
            <div class="stat-value">{{ e($s['value']) }}</div>
            {{-- <div class="stat-change {{ $s['dir'] }}">
                {{ $s['dir'] === 'up' ? '↑' : '↓' }} {{ e($s['change']) }} this month
            </div> --}}
        </div>
    @endforeach
</div>

{{-- Chart Placeholder --}}
<div style="display:grid;grid-template-columns:2fr 1fr;gap:1.5rem;margin-bottom:2rem">
    <div class="chart-box">
        <h4>Revenue Overview</h4>
        {{-- <div class="chart-placeholder">📈 Connect your analytics backend to render charts here</div> --}}
        <canvas id="bar-revenue"></canvas>
    </div>
    <div class="chart-box">
        <h4>Sales by Category</h4>
        {{-- <div class="chart-placeholder">🥧 Pie chart</div> --}}
        <canvas id="pie-revenue"></canvas>
    </div>
</div>

{{-- Recent Orders --}}
<div class="chart-box" style="margin-bottom:2rem">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem">
        <h4>Recent Orders</h4>
        <a href="/admin/orders" class="btn btn-ghost btn-sm">View All</a>
    </div>
    <div style="overflow-x:auto">
        <table class="data-table">
            <thead>
                <tr>
                    <th>Order ID</th>
                    <th>Customer</th>
                    <th>Total</th>
                    {{-- <th>Status</th> --}}
                    <th>Date</th>
                    <th></th>
                </tr>
            </thead>
            <tbody>
                @foreach ($recent_orders as $order)
                    <tr>
                        <td>{{ ($order->product_order_id) }}</td>
                        <td>{{ ($order->customer_name) }}</td>
                        <td>{{ number_format($order->payment_amount) }}</td>
                        {{-- <td><span class="order-status status-{{ $order['status'] }}">{{ ucfirst($order['status']) }}</span> --}}
                        </td>
                        <td>{{ ($order->created_at) }}</td>
                        <td><a href="/admin/pages/order-detail.php?id={{ urlencode($order['id']) }}"
                                class="btn btn-ghost btn-sm">View</a>
                        </td>
                    </tr>
                @endforeach
            </tbody>
        </table>
    </div>
</div>

{{-- Top Products --}}
<div class="chart-box">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem">
        <h4>Top Products This Month</h4>
        <a href="/admin/products" class="btn btn-ghost btn-sm">All Products</a>
    </div>
    <table class="data-table">
        <thead>
            <tr>
                <th>Product</th>
                <th>Units Sold</th>
                <th>Revenue</th>
                <th>Stock</th>
            </tr>
        </thead>
        <tbody>
            @foreach ($top_products as $p)
                <tr>
                    <td>{{ $p->product_name }}</td>
                    <td>{{ $p->product_sold }}</td>
                    <td>{{ number_format($p->product_revenue) }}</td>
                    <td>
                        <span class="stock-badge {{ $p['stock'] <= 5 ? 'stock-low' : 'stock-in' }}">
                            {{ $p->product_count }} left
                        </span>
                    </td>
                </tr>
            @endforeach
        </tbody>
    </table>
</div>
