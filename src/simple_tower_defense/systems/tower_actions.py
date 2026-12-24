"""TowerActionsMixin extracted from Game without changing gameplay."""

from simple_tower_defense.core import challenges, statistics


class TowerActionsMixin:
    def clear_selection(self):
        self.selected_config = self.selected_tower = None

    def tower_available(self, tower_id):
        return challenges.tower_allowed(tower_id, self.modifiers) and (
            self.game_mode != "Campaign" or tower_id in self.campaign_towers
        )

    def select_tower_type(self, tower_id):
        if not self.tower_available(tower_id):
            self.clear_selection()
            return
        self.selected_tower = None
        self.selected_config = self.tower_configs[tower_id]

    def purchase_tower(self, grid_position):
        if self.selected_config is not None and not self.tower_available(self.selected_config.id):
            return False
        if self.selected_config is None or self.game_over or self.victory:
            return False
        tower = self.placement.place(grid_position, self.selected_config, self.gold)
        if tower is None:
            return False
        self.gold -= tower.config.cost
        statistics.add(self.run_statistics, "built", tower=tower.config.id)
        statistics.add(self.run_statistics, "spent", tower.config.cost)
        self.audio.play("purchase")
        return True

    def available_upgrade_cost(self, tower):
        if tower and tower.level < challenges.max_level(self.modifiers):
            return tower.upgrade_cost
        return None

    def upgrade_selected(self):
        if self.available_upgrade_cost(self.selected_tower) and not (
            self.game_over or self.victory
        ):
            before_gold = self.gold
            self.gold -= self.selected_tower.upgrade(self.gold)
            if self.gold < before_gold:
                self.audio.play("upgrade")
                statistics.add(self.run_statistics, "upgraded", tower=self.selected_tower.config.id)
                statistics.add(self.run_statistics, "spent", before_gold - self.gold)

    def specialization_buttons(self):
        """Use two halves of the existing Upgrade button for the final choice."""
        tower = self.selected_tower
        if (
            tower is None
            or tower.specialization_cost is None
            or challenges.max_level(self.modifiers) < 3
        ):
            return ()
        left = self.upgrade_button.copy()
        left.width = (left.width - 4) // 2
        right = self.upgrade_button.copy()
        right.left = left.right + 4
        right.width = self.upgrade_button.right - right.left
        return ((left, "power"), (right, "utility"))

    def specialize_selected(self, branch):
        """Apply an affordable specialization and record it as an upgrade."""
        if (
            self.selected_tower is None
            or self.game_over
            or self.victory
            or challenges.max_level(self.modifiers) < 3
        ):
            return False
        tower = self.selected_tower
        cost = tower.specialize(branch, self.gold)
        if not cost:
            return False
        self.gold -= cost
        self.audio.play("upgrade")
        statistics.add(self.run_statistics, "upgraded", tower=tower.config.id)
        statistics.add(self.run_statistics, "spent", cost, tower.config.id)
        return True

    def sell_selected(self):
        if self.selected_tower is not None and not (self.game_over or self.victory):
            tower = self.selected_tower
            self.gold += tower.sell_value
            statistics.add(self.run_statistics, "sold", tower=tower.config.id)
            statistics.add(self.run_statistics, "earned", tower.sell_value)
            self.audio.play("sell")
            del self.placement.towers[tower.grid_position]
            self.clear_selection()
