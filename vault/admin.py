from django.contrib import admin
from vault import models

# class SecureNoteAdmin(admin.ModelAdmin):
    #pass

admin.site.register(models.SecureNote)