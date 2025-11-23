from django.core.management.base import BaseCommand
from django.utils import timezone
import yfinance as yf
from apps.portfolio.models import Asset
from apps.advisor.models import MarketData
from decimal import Decimal


class Command(BaseCommand):
    help = 'Fetch and update market data from Yahoo Finance'

    def add_arguments(self, parser):
        parser.add_argument('--period', type=str, default='1mo', help='Period to fetch data for')
        parser.add_argument('--create-assets', action='store_true', help='Create asset records if they don\'t exist')

    def handle(self, *args, **options):
        period = options['period']
        create_assets = options['create_assets']

        assets_data = {
            '^IRX': {'name': '13-Week Treasury Bill', 'asset_type': 'CASH', 'risk_level': 'Very Low',
                     'description': 'Risk-free rate proxy'},
            'AGG': {'name': 'iShares Core U.S. Aggregate Bond ETF', 'asset_type': 'BOND', 'risk_level': 'Low',
                    'description': 'Broad exposure to U.S. investment-grade bonds'},
            'SPY': {'name': 'SPDR S&P 500 ETF Trust', 'asset_type': 'ETF', 'risk_level': 'Medium',
                    'description': 'Tracks the S&P 500 index'},
            'EFA': {'name': 'iShares MSCI EAFE ETF', 'asset_type': 'ETF', 'risk_level': 'Medium-High',
                    'description': 'International developed markets'},
            'EEM': {'name': 'iShares MSCI Emerging Markets ETF', 'asset_type': 'ETF', 'risk_level': 'High',
                    'description': 'Emerging market equities'},
            'VNQ': {'name': 'Vanguard Real Estate ETF', 'asset_type': 'REIT', 'risk_level': 'Medium-High',
                    'description': 'U.S. real estate investment trusts'},
            'GLD': {'name': 'SPDR Gold Shares', 'asset_type': 'COMMODITY', 'risk_level': 'Medium',
                    'description': 'Physical gold holdings'},
        }

        self.stdout.write(self.style.SUCCESS(f'\nFetching market data (period: {period})...\n'))

        successful = 0
        failed = 0

        for ticker, info in assets_data.items():
            try:
                self.stdout.write(f'Processing {ticker}...')

                if create_assets:
                    asset, created = Asset.objects.update_or_create(ticker=ticker, defaults=info)
                    if created:
                        self.stdout.write(self.style.SUCCESS(f'  ✓ Created asset: {ticker}'))
                else:
                    asset = Asset.objects.get(ticker=ticker)

                stock = yf.Ticker(ticker)
                hist = stock.history(period=period)

                if hist.empty:
                    self.stdout.write(self.style.WARNING(f'  ⚠ No data returned for {ticker}'))
                    failed += 1
                    continue

                latest_price = Decimal(str(hist['Close'].iloc[-1]))
                asset.current_price = latest_price
                asset.last_updated = timezone.now()
                asset.save()

                data_count = 0
                for date, row in hist.iterrows():
                    MarketData.objects.update_or_create(
                        ticker=ticker,
                        date=date.date(),
                        defaults={
                            'open_price': Decimal(str(row['Open'])),
                            'high_price': Decimal(str(row['High'])),
                            'low_price': Decimal(str(row['Low'])),
                            'close_price': Decimal(str(row['Close'])),
                            'volume': int(row['Volume']),
                        }
                    )
                    data_count += 1

                self.stdout.write(self.style.SUCCESS(f'  ✓ {ticker}: ${latest_price:.2f} ({data_count} data points)'))
                successful += 1

            except Asset.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'  ✗ Asset {ticker} not found. Use --create-assets to create it.'))
                failed += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  ✗ Error fetching {ticker}: {e}'))
                failed += 1

        self.stdout.write('\n' + '=' * 60)
        self.stdout.write(self.style.SUCCESS(f'Successfully updated: {successful}'))
        if failed > 0:
            self.stdout.write(self.style.ERROR(f'Failed: {failed}'))
        self.stdout.write('=' * 60 + '\n')
