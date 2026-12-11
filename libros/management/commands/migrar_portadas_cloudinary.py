from pathlib import Path

import cloudinary.uploader
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = (
        "Sube a Cloudinary las imágenes que ya existen en media/portadas, "
        "manteniendo el public_id esperado por los ImageField actuales."
    )

    def handle(self, *args, **options):
        if not getattr(settings, "CLOUDINARY_CONFIGURED", False):
            raise CommandError(
                "Cloudinary no está configurado. Agrega CLOUDINARY_CLOUD_NAME, "
                "CLOUDINARY_API_KEY y CLOUDINARY_API_SECRET a tu archivo .env local."
            )

        carpeta = Path(settings.MEDIA_ROOT) / "portadas"
        if not carpeta.is_dir():
            raise CommandError(f"No existe la carpeta de portadas: {carpeta}")

        extensiones = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff"}
        imagenes = sorted(
            archivo for archivo in carpeta.iterdir()
            if archivo.is_file() and archivo.suffix.lower() in extensiones
        )

        if not imagenes:
            self.stdout.write(self.style.WARNING("No encontré imágenes en media/portadas."))
            return

        prefijo = settings.MEDIA_URL.strip("/")
        subidas = 0
        errores = 0

        self.stdout.write(f"Encontré {len(imagenes)} imágenes de portada.")

        for archivo in imagenes:
            partes = [parte for parte in (prefijo, "portadas", archivo.stem) if parte]
            public_id = "/".join(partes)
            try:
                cloudinary.uploader.upload(
                    str(archivo),
                    public_id=public_id,
                    resource_type="image",
                    overwrite=True,
                    invalidate=True,
                    tags=["media"],
                )
                subidas += 1
                self.stdout.write(self.style.SUCCESS(f"Subida: {archivo.name}"))
            except Exception as exc:
                errores += 1
                self.stderr.write(self.style.ERROR(f"Falló {archivo.name}: {exc}"))

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(f"Imágenes subidas correctamente: {subidas}"))
        if errores:
            self.stdout.write(self.style.ERROR(f"Imágenes con error: {errores}"))
            raise CommandError("Algunas portadas no se pudieron subir. Revisa los mensajes anteriores.")

        self.stdout.write(
            self.style.SUCCESS(
                "Listo. No se modificó TiDB ni se ejecutaron migraciones. "
                "Las rutas antiguas portadas/nombre.extensión siguen siendo válidas."
            )
        )
