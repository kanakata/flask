<x-user.header></x-user.header>
<div class="page-hero">
    <div class="container">
        <h1>Press</h1>
        <nav class="breadcrumb">
            <a href="/">Home</a>
            <span class="breadcrumb-sep">›</span>
            <span>Press</span>
        </nav>
    </div>
</div>

<section class="section">
    <div class="container">
        <p style="color:var(--text-muted);margin-bottom:2rem">Last updated: {{ date('F j, Y') }}</p>
        @forelse ($press as $p)
            <div
                style="margin-bottom:2.5rem; background: var(--surface-2); border-radius: 5px; padding: 10px; border-left: 2px solid var(--gold)">
                <h3 style="margin-bottom:0.75rem;color:var(--gold)">{{ $p->announcement }}</h3>
                <p style="line-height:1.9">Expiry: {{ $p->expiry }}</p>
            </div>
        @empty
            <div
                style="margin-bottom:2.5rem; background: var(--surface-2); border-radius: 5px; padding: 10px; border-left: 2px solid var(--gold)">
                <h3 style="margin-bottom:0.75rem;color:var(--gold)">No announcements!!</h3>
            </div>
        @endforelse
</section>

<style>
    details[open] summary span {
        transform: rotate(45deg);
        display: inline-block;
    }

    details summary::-webkit-details-marker {
        display: none;
    }
</style>
<x-user.footer></x-user.footer>
