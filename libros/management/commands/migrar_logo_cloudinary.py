from pathlib import Path

import cloudinary.uploader
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Sube el logo actual de media/logo_biblioteca a Cloudinary."

    def handle(self, *args, **options):
        if not getattr(settings, "CLOUDINARY_CONFIGURED", False):
            raise CommandError(
                "Cloudinary no está configurado. Revisa las tres variables "
                "CLOUDINARY_* en tu archivo .env."
            )

        carpeta = Path(settings.MEDIA_ROOT) / "logo_biblioteca"
        extensiones = (".jpg", ".jpeg", ".png", ".webp")
        archivo = next(
            (carpeta / f"logo_biblioteca{ext}" for ext in extensiones
             if (carpeta / f"logo_biblioteca{ext}").is_file()),
            None,
        )

        if archivo is None:
            raise CommandError(
                "No encontré media/logo_biblioteca/logo_biblioteca.jpg "
                "(ni sus variantes .jpeg, .png o .webp)."
            )

        prefijo = settings.MEDIA_URL.strip("/")
        public_id = "/".join(
            parte for parte in (
                prefijo,
                "logo_biblioteca",
                "logo_biblioteca",
            ) if parte
        )

        try:
            resultado = cloudinary.uploader.upload(
                str(archivo),
                public_id=public_id,
                resource_type="image",
                overwrite=True,
                invalidate=True,
                tags=["media", "logo-biblioteca"],
            )
        except Exception as exc:
            raise CommandError(f"No se pudo subir el logo: {exc}") from exc

        self.stdout.write(self.style.SUCCESS("Logo subido correctamente."))
        self.stdout.write(self.style.SUCCESS(resultado.get("secure_url", "")))
        self.stdout.write(
            self.style.SUCCESS(
                "No se modificó TiDB. El encabezado ahora podrá obtener "
                "el logo desde Cloudinary."
            )
        )
