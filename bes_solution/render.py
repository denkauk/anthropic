import io

from PIL import Image, ImageDraw, ImageFont
from shapely import box

WIDTH = 1200
MAX_HEIGHT = 1200


def lines_of(shape):
    for part in getattr(shape, 'geoms', [shape]):
        if hasattr(part, 'geoms'):
            yield from lines_of(part)
        elif part.geom_type == 'Polygon':
            yield part.exterior.coords
            yield from (ring.coords for ring in part.interiors)
        elif part.geom_type == 'LineString':
            yield part.coords


def region_png(editor, bounds):
    left, bottom, right, top = bounds
    scale = min(WIDTH / (right - left), MAX_HEIGHT / (top - bottom))
    image = Image.new('RGB', (round((right - left) * scale), round((top - bottom) * scale)), 'white')
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=max(9, min(20, round(scale * 2.2))))
    region = box(*bounds)

    def pixel(point):
        return (point[0] - left) * scale, (top - point[1]) * scale

    for i in editor.drawing.tree.query(region, predicate='intersects'):
        for line in lines_of(editor.drawing.obstacles[i]):
            draw.line([pixel(p) for p in line], fill='#a0a0a0', width=1)
    for tag in editor.tags.values():
        if not (tag.tag.intersects(region) or tag.leader.intersects(region)):
            continue
        draw.line([pixel(p) for p in tag.leader.coords], fill='#15803d', width=2)
        x1, y1, x2, y2 = tag.tag.bounds
        draw.rectangle([pixel((x1, y2)), pixel((x2, y1))], outline='#1e3a8a', width=2)
        draw.text(pixel(((x1 + x2) / 2, (y1 + y2) / 2)), tag.target_id[-4:], fill='#1e3a8a', font=font, anchor='mm')
    for target_id in editor.missing():
        x, y = pixel(editor.targets[target_id]['anchor'])
        draw.ellipse([x - 5, y - 5, x + 5, y + 5], fill='#ea580c')

    buffer = io.BytesIO()
    image.save(buffer, 'PNG')
    return buffer.getvalue()
