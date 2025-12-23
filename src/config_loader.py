import yaml
import os

class Config:
    def __init__(self, config_path='config/config.yaml'):
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

    @property
    def account_size(self):
        return self.config['trading']['account_size']

    @property
    def risk_per_trade_percent(self):
        return self.config['trading']['risk_per_trade_percent']

    @property
    def max_open_positions(self):
        return self.config['trading']['max_open_positions']

    @property
    def is_paper_trading(self):
        return self.config['trading']['paper_trading']

    @property
    def db_path(self):
        return self.config['paths']['database']

    @property
    def telegram_token(self):
        return self.config['telegram']['bot_token']

    @property
    def telegram_chat_id(self):
        return self.config['telegram']['chat_id']

    def get_filter_config(self):
        return self.config['filters']

# Global instance
try:
    cfg = Config()
except FileNotFoundError:
    cfg = None
