import os
import re

website_dir = '/Users/leo/Desktop/stitch/website'
files = {
    'index.html': 'index.html',
    'collections.html': 'collections.html',
    'product_detail.html': 'product_detail.html',
    'shopping_bag.html': 'shopping_bag.html'
}

MOBILE_MENU_HTML = """
<!-- Mobile Menu Overlay -->
<div id="mobile-menu" class="fixed inset-0 z-40 bg-white/95 backdrop-blur-3xl transform translate-x-full transition-transform duration-500 flex flex-col pt-32 px-12">
    <button id="close-menu" class="absolute top-8 right-6 text-neutral-900">
        <span class="material-symbols-outlined text-3xl">close</span>
    </button>
    <nav class="flex flex-col space-y-8">
        <a href="collections.html" class="font-noto-serif text-2xl uppercase tracking-[0.2em] text-neutral-900 border-b border-outline-variant/30 pb-4">Collections</a>
        <a href="product_detail.html" class="font-noto-serif text-2xl uppercase tracking-[0.2em] text-neutral-900 border-b border-outline-variant/30 pb-4">High Jewelry</a>
        <a href="#" class="font-noto-serif text-2xl uppercase tracking-[0.2em] text-neutral-900 border-b border-outline-variant/30 pb-4">Bespoke</a>
        <a href="#" class="font-noto-serif text-2xl uppercase tracking-[0.2em] text-neutral-900 border-b border-outline-variant/30 pb-4">Heritage</a>
    </nav>
</div>
"""

MENU_JS = """
<!-- Mobile Menu JS -->
<script>
    document.addEventListener("DOMContentLoaded", () => {
        const menuToggle = document.getElementById("menu-toggle");
        const mobileMenu = document.getElementById("mobile-menu");
        const closeMenu = document.getElementById("close-menu");

        if(menuToggle && mobileMenu && closeMenu) {
            menuToggle.addEventListener("click", () => {
                mobileMenu.classList.remove("translate-x-full");
            });
            closeMenu.addEventListener("click", () => {
                mobileMenu.classList.add("translate-x-full");
            });
        }
    });
</script>
</body>
"""

for filename in files.values():
    filepath = os.path.join(website_dir, filename)
    with open(filepath, 'r') as f:
        content = f.read()

    # 1. Add links to collections
    content = content.replace('href="#">Collections</a>', 'href="collections.html">Collections</a>')
    
    # 2. Add links to Product detail (using High Jewelry or Necklaces)
    content = content.replace('href="#">High Jewelry</a>', 'href="product_detail.html">High Jewelry</a>')
    content = content.replace('href="#">Necklaces</a>', 'href="product_detail.html">Necklaces</a>')

    # 3. Add link to shopping bag based on the icon.
    # We will replace any button or a-tag wrapping shopping_bag to an <a> tag linking to shopping_bag.html
    # In index.html
    content = re.sub(r'<button class="[^"]*">\s*<span class="material-symbols-outlined" data-icon="shopping_bag">shopping_bag</span>\s*</button>',
                     r'<a href="shopping_bag.html" class="hover:opacity-70 transition-opacity flex items-center"><span class="material-symbols-outlined" data-icon="shopping_bag">shopping_bag</span></a>', content)
    
    # In collections.html and product_detail.html
    content = re.sub(r'<button class="[^"]*shopping_bag[^"]*">\s*shopping_bag\s*</button>',
                     r'<a href="shopping_bag.html" class="material-symbols-outlined text-neutral-600 dark:text-neutral-400 hover:text-primary transition-colors">shopping_bag</a>', content)
    
    # In shopping bag (already has an absolute positioned badge)
    content = re.sub(r'<button class="text-\[#775a19\][^"]* flex items-center relative">\s*<span class="material-symbols-outlined" data-icon="shopping_bag">shopping_bag</span>\s*<span class="absolute[^>]*>2</span>\s*</button>',
                     r'<a href="shopping_bag.html" class="text-[#775a19] dark:text-[#C5A059] flex items-center relative"><span class="material-symbols-outlined" data-icon="shopping_bag">shopping_bag</span><span class="absolute -top-2 -right-2 text-[10px] bg-primary text-on-primary w-4 h-4 flex items-center justify-center rounded-full">2</span></a>', content)

    # In product detail (it has a button directly holding the icon)
    content = re.sub(r'<button class="Active: opacity-80 transition-opacity">\s*<span class="material-symbols-outlined" data-icon="shopping_bag">shopping_bag</span>\s*</button>',
                     r'<a href="shopping_bag.html" class="Active: opacity-80 transition-opacity flex items-center"><span class="material-symbols-outlined" data-icon="shopping_bag">shopping_bag</span></a>', content)


    # 4. Wrap Brand Logo in index.html link
    content = re.sub(r'<div class="text-2xl font-noto-serif([^"]*)">\s*Aurelian Heritage\s*</div>',
                    r'<a href="index.html" class="text-2xl font-noto-serif\1 block">\n                Aurelian Heritage\n            </a>', content)

    # 5. Fix mobile menu toggle across pages
    # index.html has:
    # <button class="md:hidden">
    # <span class="material-symbols-outlined" data-icon="menu">menu</span>
    # </button>
    content = content.replace('<button class="md:hidden">', '<button id="menu-toggle" class="md:hidden">')

    # Add mobile toggle to other files if missing under actions
    if 'data-icon="menu"' not in content:
        # In collections it ends with </button>\n</div>\n</div>\n</header>
        content = re.sub(r'shopping_bag([^>]*)>(.*?)person\s*</button>\s*</div>',
                         r'shopping_bag\1>\2person</button>\n        <button id="menu-toggle" class="md:hidden hover:opacity-70 transition-opacity"><span class="material-symbols-outlined">menu</span></button>\n      </div>', content)
        
        # Also in shopping bag
        content = re.sub(r'data-icon="person">person</span>\s*</button>\s*</div>',
                         r'data-icon="person">person</span>\n        </button>\n        <button id="menu-toggle" class="md:hidden hover:opacity-70 transition-opacity ml-4"><span class="material-symbols-outlined">menu</span></button>\n      </div>', content)

    # 6. Inject Mobile Menu HTML right before </header> or </nav>
    if '</header>' in content:
        content = content.replace('</header>', '</header>\n' + MOBILE_MENU_HTML)
    elif '</nav>' in content:
        # Avoid replacing all navs, just the top one based on z-50
        content = re.sub(r'(</nav>.*?)<main', MOBILE_MENU_HTML + r'\n\1<main', content, flags=re.DOTALL)

    # 7. Inject JS
    content = content.replace('</body>', MENU_JS)

    # 8. Fix Product Detail Header which uses <nav> instead of <header>
    if filename == 'product_detail.html':
        content = content.replace('<nav class="fixed top-0', '<header class="fixed top-0')
        content = re.sub(r'</div>\n</nav>\n<main', r'</div>\n</header>\n' + MOBILE_MENU_HTML + r'\n<main', content)

    # 9. Add link to Home from Brand Name in footer
    content = re.sub(r'<div class="font-noto-serif text-lg([^"]*)">\s*AURELIAN HERITAGE\s*</div>',
                    r'<a href="index.html" class="font-noto-serif text-lg\1 block">\n                AURELIAN HERITAGE\n            </a>', content)
    
    with open(filepath, 'w') as f:
        f.write(content)

print("Files updated successfully.")
