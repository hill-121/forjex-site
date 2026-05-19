#!/usr/bin/env python3
"""
Merge products.html into products-full.html following these rules:
1. Real product images from products.html replace emoji icons in products-full.html
2. 非标自动化设备 section added before footer
3. 过程控制与仪器仪表 section inserted after 机械及自动化 block
4. Keep header, footer, CSS unchanged
"""

import re

# Read both files
with open('products-full.html', 'r', encoding='utf-8') as f:
    full_content = f.read()

with open('products.html', 'r', encoding='utf-8') as f:
    products_content = f.read()

# ============================================================
# STEP 1: Extract image mappings from products.html
# ============================================================
img_products = []
item_pattern = re.compile(
    r'<div class="product-item">\s*'
    r'<img src="([^"]+)" alt="([^"]+)"[^>]*>\s*'
    r'<h4>([^<]+)</h4>',
    re.DOTALL
)
for m in item_pattern.finditer(products_content):
    img_products.append({
        'img_src': m.group(1),
        'alt': m.group(2),
        'name': m.group(3)
    })

print("Found products with images in products.html:")
for p in img_products:
    print(f"  - {p['name']}: {p['img_src']}")

# ============================================================
# STEP 2: Replace emoji product-img divs with real images
# ============================================================

# Find all product-name divs in products-full.html along with their positions
# We need to find: <div class="product-img">EMOJI</div> that precedes each product-name
name_pattern = re.compile(r'<div class="product-name">([^<]+)</div>')
img_div_pattern = re.compile(r'<div class="product-img">[^<]*</div>')

# For each product-name, find the preceding product-img div
full_names = list(name_pattern.finditer(full_content))
print(f"\nFound {len(full_names)} product names in products-full.html")

# Build list of (img_div_pos, img_div_end, product_name) tuples
replacement_candidates = []
for name_match in full_names:
    name = name_match.group(1).strip()
    # Search backwards from the name to find the nearest product-img div
    search_start = name_match.start()
    # Look in the range [search_start - 500, search_start]
    search_region = full_content[max(0, search_start - 500):search_start]
    img_matches = list(img_div_pattern.finditer(search_region))
    if img_matches:
        img_match = img_matches[-1]  # Last one before the name
        abs_start = max(0, search_start - 500) + img_match.start()
        abs_end = max(0, search_start - 500) + img_match.end()
        replacement_candidates.append((abs_start, abs_end, name))

print(f"Found {len(replacement_candidates)} product-img divs to potentially replace")

# Now match images to product names
matched = {}  # position -> img_info
used_images = set()

for abs_start, abs_end, card_name in replacement_candidates:
    best_match = None
    best_score = 0
    
    for p in img_products:
        if p['img_src'] in used_images:
            continue
        
        # Check for keyword/substring matches
        card_lower = card_name.lower()
        prod_lower = p['name'].lower()
        alt_lower = p['alt'].lower()
        
        if prod_lower in card_lower or card_lower in prod_lower:
            score = 100
        elif alt_lower in card_lower or card_lower in alt_lower:
            score = 80
        else:
            # Check keyword overlap for key terms
            key_terms = ['机器人', 'plc', '液压', '气动', '智能制造', '柔性', '仓库', '工业', '协作', 'scara']
            score = 0
            for term in key_terms:
                if term in card_lower and term in prod_lower:
                    score += 20
        
        if score > best_score:
            best_score = score
            best_match = p
    
    if best_match and best_score >= 20:
        matched[abs_start] = (abs_end, best_match)
        used_images.add(best_match['img_src'])
        print(f"  MATCH: '{card_name}' -> '{best_match['name']}' (score={best_score})")
    else:
        pass  # No match, keep emoji

# Apply replacements from end to start
sorted_positions = sorted(matched.keys(), reverse=True)
for pos in sorted_positions:
    abs_end, img = matched[pos]
    new_img_tag = f'<img src="{img["img_src"]}" alt="{img["alt"]}" style="width:100%; height:200px; object-fit:cover; border-bottom:1px solid #e5e7eb;">'
    full_content = full_content[:pos] + new_img_tag + full_content[abs_end:]

print(f"\nReplaced {len(matched)} emoji icons with real images")

# ============================================================
# STEP 3: Add 过程控制与仪器仪表 section after 机械及自动化 block
# ============================================================

# Find the end of 机械及自动化 block - it's the </div> closing the category-block
# Look for the pattern: </div>\n            \n            <!-- 新能源汽车
mech_end_marker = '<!-- 新能源汽车实训设备 -->'
mech_end_pos = full_content.find(mech_end_marker)

if mech_end_pos != -1:
    # Find the newline before this marker
    line_start = full_content.rfind('\n', 0, mech_end_pos)
    
    process_control_section = '''
            <!-- 过程控制与仪器仪表 -->
            <div class="category-block">
                <div class="category-header" style="background:linear-gradient(135deg, #0891b2 0%, #06b6d4 100%);">
                    <h2>📊 过程控制与仪器仪表 (3款)</h2>
                    <span class="category-count">3 型号</span>
                </div>
                <div class="product-grid">
                    <div class="product-card">
                        <div class="product-img" style="font-size:3rem;">📏</div>
                        <div class="product-info">
                            <div class="product-model">FJ-FLOW</div>
                            <div class="product-name">流量计系列</div>
                            <div class="product-specs">
                                <div class="spec-item"><span class="spec-label">类型</span><span class="spec-value">电磁/涡街/涡轮/超声波</span></div>
                                <div class="spec-item"><span class="spec-label">品牌</span><span class="spec-value">E+H、横河、科隆</span></div>
                                <div class="spec-item"><span class="spec-label">口径</span><span class="spec-value">DN15-DN300</span></div>
                                <div class="spec-item"><span class="spec-label">输出</span><span class="spec-value">4-20mA、HART、PROFIBUS</span></div>
                            </div>
                            <button class="product-btn">查看详情</button>
                        </div>
                    </div>
                    <div class="product-card">
                        <div class="product-img" style="font-size:3rem;">🌡️</div>
                        <div class="product-info">
                            <div class="product-model">FJ-PT</div>
                            <div class="product-name">压力/温度变送器</div>
                            <div class="product-specs">
                                <div class="spec-item"><span class="spec-label">精度</span><span class="spec-value">0.075% FS</span></div>
                                <div class="spec-item"><span class="spec-label">输出</span><span class="spec-value">4-20mA+HART</span></div>
                                <div class="spec-item"><span class="spec-label">防爆</span><span class="spec-value">Ex d IIC T6可选</span></div>
                                <div class="spec-item"><span class="spec-label">特点</span><span class="spec-value">智能远程校准</span></div>
                            </div>
                            <button class="product-btn">查看详情</button>
                        </div>
                    </div>
                    <div class="product-card">
                        <div class="product-img" style="font-size:3rem;">💧</div>
                        <div class="product-info">
                            <div class="product-model">FJ-LEVEL</div>
                            <div class="product-name">液位测量仪表</div>
                            <div class="product-specs">
                                <div class="spec-item"><span class="spec-label">类型</span><span class="spec-value">磁翻板/雷达/差压/浮球</span></div>
                                <div class="spec-item"><span class="spec-label">测量范围</span><span class="spec-value">0-20m</span></div>
                                <div class="spec-item"><span class="spec-label">精度</span><span class="spec-value">±3mm-±10mm</span></div>
                                <div class="spec-item"><span class="spec-label">输出</span><span class="spec-value">4-20mA、RS485</span></div>
                            </div>
                            <button class="product-btn">查看详情</button>
                        </div>
                    </div>
                </div>
            </div>
'''
    insert_pos = line_start + 1
    full_content = full_content[:insert_pos] + process_control_section + full_content[insert_pos:]
    print("Inserted 过程控制与仪器仪表 section after 机械及自动化 block")
else:
    print("WARNING: Could not find insertion point for 过程控制与仪器仪表!")

# ============================================================
# STEP 4: Add 非标自动化设备 section before footer
# ============================================================

footer_marker = '    <footer id="contact">'
footer_pos = full_content.find(footer_marker)

if footer_pos != -1:
    line_start = full_content.rfind('\n', 0, footer_pos)
    
    nonstandard_section = '''
            <!-- 非标自动化设备 -->
            <div class="category-block">
                <div class="category-header" style="background:linear-gradient(135deg, #4f46e5 0%, #6366f1 100%);">
                    <h2>🔧 非标自动化设备 (3款)</h2>
                    <span class="category-count">3 型号</span>
                </div>
                <div class="product-grid">
                    <div class="product-card">
                        <div class="product-img" style="font-size:3rem;">🏭</div>
                        <div class="product-info">
                            <div class="product-model">FJ-CUSTOM</div>
                            <div class="product-name">定制化自动化产线</div>
                            <div class="product-specs">
                                <div class="spec-item"><span class="spec-label">服务</span><span class="spec-value">按需定制</span></div>
                                <div class="spec-item"><span class="spec-label">包含</span><span class="spec-value">控制/检测/包装</span></div>
                                <div class="spec-item"><span class="spec-label">设计</span><span class="spec-value">3D建模</span></div>
                                <div class="spec-item"><span class="spec-label">交付</span><span class="spec-value">交钥匙工程</span></div>
                            </div>
                            <button class="product-btn">查看详情</button>
                        </div>
                    </div>
                    <div class="product-card">
                        <div class="product-img" style="font-size:3rem;">⚙️</div>
                        <div class="product-info">
                            <div class="product-model">FJ-SPECIAL</div>
                            <div class="product-name">专机设备</div>
                            <div class="product-specs">
                                <div class="spec-item"><span class="spec-label">设计</span><span class="spec-value">特定工序专用</span></div>
                                <div class="spec-item"><span class="spec-label">效率</span><span class="spec-value">提升30%+</span></div>
                                <div class="spec-item"><span class="spec-label">一致性</span><span class="spec-value">高</span></div>
                                <div class="spec-item"><span class="spec-label">服务</span><span class="spec-value">终身维护</span></div>
                            </div>
                            <button class="product-btn">查看详情</button>
                        </div>
                    </div>
                    <div class="product-card">
                        <div class="product-img" style="font-size:3rem;">🔩</div>
                        <div class="product-info">
                            <div class="product-model">FJ-FIXTURE</div>
                            <div class="product-name">工装夹具设计制造</div>
                            <div class="product-specs">
                                <div class="spec-item"><span class="spec-label">精度</span><span class="spec-value">±0.01mm</span></div>
                                <div class="spec-item"><span class="spec-label">材料</span><span class="spec-value">钢/铝/非金属</span></div>
                                <div class="spec-item"><span class="spec-label">设计</span><span class="spec-value">CAD/CAM</span></div>
                                <div class="spec-item"><span class="spec-label">应用</span><span class="spec-value">定位/固定</span></div>
                            </div>
                            <button class="product-btn">查看详情</button>
                        </div>
                    </div>
                </div>
            </div>
'''
    insert_pos = line_start + 1
    full_content = full_content[:insert_pos] + nonstandard_section + full_content[insert_pos:]
    print("Inserted 非标自动化设备 section before footer")
else:
    print("WARNING: Could not find footer marker!")

# ============================================================
# STEP 5: Write the merged file
# ============================================================

with open('products-full.html', 'w', encoding='utf-8') as f:
    f.write(full_content)

print(f"\nDone! products-full.html updated. New size: {len(full_content)} chars")
