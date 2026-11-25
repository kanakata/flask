@php
    $rating = (float) ($product->product_rating ?? 0);
    $reviews = (int) (/*$product['review_count']*/ "" ?? 0);
    $in_wish = (bool) (/*$product['in_wishlist']*/ "" ?? false);
    $stars = str_repeat('★', round($rating)) . str_repeat('☆', 5 - round($rating));
@endphp


<div class="product-card">

    <div class="product-image-wrap">

        @if($product->product_badge == "available")
            <a href="/user/product/{{ $product->product_id }}" class="product-link">
                <img src="{{ asset("storage/product-images/" . $product->product_image) }}"
                    alt="{{ $product->product_image}}" loading="lazy">
            </a>
        @else
            <a class="product-link">
                <img src="{{ asset("storage/product-images/" . $product->product_image) }}"
                    alt="{{ ($product->product_name) }}" loading="lazy">
            </a>
        @endif

        @if ($product->product_badge)
            <div class="product-badges">
                <span class="product-badge badge-{{ ($product->product_badge) }}">
                    {{ ucfirst($product->product_badge) }}
                </span>
            </div>
        @endif

        <div class="product-actions-hover">
            <button class="btn-add-cart" data-action="add-to-cart" data-id="{{ ($product->product_id) }}"
                data-name="{{ ($product->product_name) }}" data-price="{{ ($product->product_price) }}" data-discount={{ $product->product_discount ?? 0}} data-color={{ count(explode(",", $product->product_color)) > 1 ? : $product->product_color }} data-image={{ asset("storage/product-images/" . $product->product_image) }}
                {{ ($product->product_badge === 'sold') ? 'disabled' : '' }}>
                {{ ($product->product_badge === 'sold') ? 'Sold Out' : 'Add to Cart' }}
            </button>
            <button class="btn-wishlist {{   $in_wish ? 'active' : '' }}" data-action="toggle-wishlist" data-id="
            {{ ($product->product_id) }}" data-name="{{   e($product->product_name) }}"
                data-price="{{ ($product->product_price) }}" data-image={{ asset("storage/product-images/" . $product->product_image) }} aria-label="Add to wishlist">{{ $in_wish ? '♥' : '♡' }}</button>
        </div>
    </div>

    <div class="product-info">

        @if (!empty($product->product_category))
            <div class="product-category">
                {{ ($product->product_category) }}
            </div>
        @endif

        @if ($product->product_badge == "available")
            <a class="product-link" href="/user/product/{{ ($product->product_id) }}">
                <h1 class="product-name">{{ ($product->product_name) }}</h1>
            </a>
        @else
            <a class="product-link">
                <h1 class="product-name">{{ ($product->product_name) }}</h1>
            </a>
        @endif


        @if ($rating > 0)
            <div class="product-rating">
                <span class="stars" title="{{ $rating }} out of 5">
                    {{ $stars }}
                </span>
                @if ($reviews > 0)
                    <span class="rating-count">(
                        {{ $reviews }})</span>
                @endif
            </div>
        @endif

        <div class="product-price">
            <span class="price-current">
                {{ price($product->product_price - $product->product_discount) }}
            </span>
            @if ($product->product_discount)
                <span class="price-old">
                    {{  price($product->product_price) }}
                </span>
            @endif
        </div>
    </div>

</div>
