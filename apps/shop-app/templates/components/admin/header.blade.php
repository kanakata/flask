<x-utils.config></x-utils.config>
@php
$adminTitle = $adminTitle ?? 'Dashboard';
$adminSection = $adminSection ?? '';
@endphp

<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="robots" content="noindex">
    <title>{{ e($adminTitle) }} — Nyathi Admin</title>
    <link rel="shortcut icon" href="/nyathi.svg" type="image/x-icon">
    @if (app()->environment("production"))
        <link rel="preconnect" href="https://fonts.googleapis.com">

        <link
            href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;600&family=Jost:wght@300;400;500;600&display=swap"
            rel="stylesheet">
    @endif

    @vite([
    "resources/css/app.css",
    "resources/css/admin.css",
])
</head>

<body class="admin-body">

    <div class="admin-layout">

        {{-- ===== SIDEBAR ===== --}}
        <aside class="admin-sidebar">

            <div class="admin-logo">
                <a href="/admin/dashboard" class="logo" style="font-size:1.1rem">Nyathi<span>.</span>
                    <small>ADMIN</small></a>
            </div>

            <nav>
                <div class="admin-nav-section">
                    <div class="admin-nav-label">Overview</div>
                    <a href="/admin/dashboard"
                        class="admin-nav-link {{ $adminSection === 'dashboard' ? 'active' : '' }}"><img src={{ asset("storage/icons/dashboard.png") }} alt="">
                        Dashboard</a>
                    {{-- <a href="/admin/analytics"
                        class="admin-nav-link {{ $adminSection === 'dashboard' ? 'active' : '' }}">📊 Analytics</a> --}}

                </div>

                <div class="admin-nav-section">
                    <div class="admin-nav-label">Catalogue</div>
                    <a href="/admin/products"
                        class="admin-nav-link {{ $adminSection === 'products' ? 'active' : '' }}"><img src={{ asset("storage/icons/stock.png") }} alt=""> Products</a>
                    <a href="/admin/product-form"
                        class="admin-nav-link {{ $adminSection === 'products' ? 'active' : '' }}"><img src={{ asset("storage/icons/form.png") }} alt=""> Product form</a>
                </div>

                <div class="admin-nav-section">
                    <div class="admin-nav-label">Sales</div>
                    <a href="/admin/orders" class="admin-nav-link {{ $adminSection === 'orders' ? 'active' : '' }}"><img src={{ asset("storage/icons/orders.png") }} alt="">
                        Orders</a>
                </div>

                <div class="admin-nav-section">
                    <div class="admin-nav-label">Users</div>
                    <a href="/admin/customers"
                        class="admin-nav-link {{ $adminSection === 'customers' ? 'active' : '' }}">
                        <img src={{ asset("storage/icons/customers.png") }} alt=""> Customers</a>
                </div>

                {{-- <div class="admin-nav-section">
                    <div class="admin-nav-label">Content</div>
                </div> --}}

                <div class="admin-nav-section">
                    <div class="admin-nav-label">System</div>
                    <a href="/admin/settings"
                        class="admin-nav-link {{ $adminSection === 'settings' ? 'active' : '' }}"><img src={{ asset("storage/icons/list.png") }} alt="">Settings</a>
                    <a href="/" target="_blank" class="admin-nav-link"><img src={{ asset("storage/icons/store.png") }} alt=""> View Store</a>
                    <a href="/admin/logout" class="admin-nav-link" style="color:var(--danger)"><img src={{ asset("storage/icons/logout.png") }} alt=""> Log Out</a>
                </div>
            </nav>

        </aside>

        {{-- ===== MAIN ===== --}}
        <main class="admin-main">
            <div class="admin-topbar">
                <h1>{{ e($adminTitle) }}</h1>
                <div style="display:flex;align-items:center;gap:1rem">
                    <span style="font-size:0.8rem;color:var(--text-muted)">{{ date('l, d M Y') }}</span>
                    <a href="/admin/logout" class="btn btn-ghost btn-sm logout" style="color:var(--danger)" >Log Out</a>
                </div>
            </div>
