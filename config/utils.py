from django.utils.text import slugify


def unique_slugify(instance, value, slug_field="slug"):
    """Create a unique slug like 'red-shirt', 'red-shirt-2' ..."""
    base = slugify(value) or "item"
    slug, n = base, 1
    qs = instance.__class__.objects.exclude(pk=instance.pk)
    while qs.filter(**{slug_field: slug}).exists():
        n += 1
        slug = f"{base}-{n}"
    return slug
