from rest_framework import serializers

from habits.choices import DAY_CHOICES
from habits.models import Habit, HabitLog


class HabitSerializer(serializers.ModelSerializer):
    days = serializers.SerializerMethodField()

    class Meta:
        model = Habit
        fields = ['id', 'name', 'xp_value', 'days_of_week', 'days', 'reminder_time', 'is_active', 'created_at']
        read_only_fields = ['created_at']

    def get_days(self, obj):
        return [day for day in obj.days_of_week.split(',') if day]

    def validate_days_of_week(self, value):
        valid = {code for code, _ in DAY_CHOICES}
        days = [day.strip().lower() for day in value.split(',') if day.strip()]
        if not days or any(day not in valid for day in days):
            raise serializers.ValidationError('Use day codes like mon,tue,wed.')
        return ','.join(days)

    def validate_xp_value(self, value):
        if value < 1 or value > 500:
            raise serializers.ValidationError('XP value must be between 1 and 500.')
        return value


class HabitWriteSerializer(HabitSerializer):
    class Meta(HabitSerializer.Meta):
        fields = ['id', 'name', 'xp_value', 'days_of_week', 'reminder_time', 'is_active']


class HabitLogSerializer(serializers.ModelSerializer):
    habit_name = serializers.CharField(source='habit.name', read_only=True)

    class Meta:
        model = HabitLog
        fields = ['id', 'habit', 'habit_name', 'date', 'xp_earned', 'created_at']
        read_only_fields = fields
