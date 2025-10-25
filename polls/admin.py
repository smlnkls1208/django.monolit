from django.contrib import admin
from .models import AdvUser, Question, Choice, Vote


@admin.register(AdvUser)
class AdvUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'is_active', 'date_joined')
    search_fields = ('username', 'email')


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2
    min_num = 2


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'pub_date', 'expires_at', 'is_active')
    list_filter = ('author', 'pub_date')
    readonly_fields = ('is_active',)
    inlines = [ChoiceInline]


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('user', 'question', 'choice', 'created_at')
    list_filter = ('question', 'user')