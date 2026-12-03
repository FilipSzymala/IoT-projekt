import { Component, DestroyRef, inject, signal } from '@angular/core';

interface Readings {
  humidity: number;
  pm25: number;
  temperature: number;
  presence: boolean;
}

type Devices = Record<'dehumidifier' | 'humidifier' | 'purifier' | 'ac', boolean>;
type Measurement = Exclude<keyof Readings, 'presence'>;

interface Snapshot {
  sensors: Readings;
  devices: Devices;
  updated: number;
  outdoor?: { temperature: number; humidity: number; active_devices: number } | null;
  manual?: boolean;
}

interface ApiState extends Snapshot {
  connected: boolean;
  ready: boolean;
}

interface Scenario {
  name: string;
  readings: Readings;
}

@Component({
  selector: 'app-root',
  templateUrl: './app.html',
})
export class App {
  protected readonly integrated = signal(false);
  protected readonly snapshot = signal<Snapshot | null>(null);
  protected readonly connecting = signal(true);
  protected readonly pending = signal(false);
  protected readonly notice = signal('');
  protected readonly grafanaUrl = '/grafana/d/inteligentny-pokoj/inteligentny-pokoj';

  protected readonly metrics: { key: Measurement; name: string; unit: string; note: string }[] = [
    { key: 'humidity', name: 'Wilgotność', unit: '%', note: 'Zakres komfortu: 50-60%' },
    { key: 'pm25', name: 'Pył PM2.5', unit: 'µg/m³', note: 'Próg demonstracyjny: 35 µg/m³' },
    { key: 'temperature', name: 'Temperatura', unit: '°C', note: 'Próg chłodzenia: 28°C' },
  ];

  protected readonly devices: { key: keyof Devices; name: string; rule: string }[] = [
    { key: 'dehumidifier', name: 'Osuszacz', rule: 'Wilgotność > 60%' },
    { key: 'humidifier', name: 'Nawilżacz', rule: 'Wilgotność < 50%' },
    { key: 'purifier', name: 'Oczyszczacz', rule: 'PM2.5 > 35 µg/m³' },
    { key: 'ac', name: 'Klimatyzacja', rule: 'Temperatura > 28°C i obecność' },
  ];

  protected readonly scenarios: Scenario[] = [
    { name: 'Wilgotno i gorąco', readings: { humidity: 70, pm25: 65, temperature: 31, presence: true } },
    { name: 'Sucho', readings: { humidity: 40, pm25: 12, temperature: 24, presence: true } },
    { name: 'Wychodzę', readings: { humidity: 55, pm25: 12, temperature: 31, presence: false } },
    { name: 'Komfort', readings: { humidity: 55, pm25: 12, temperature: 24, presence: true } },
  ];

  private readonly destroyRef = inject(DestroyRef);
  private readonly number = new Intl.NumberFormat('pl-PL', { maximumFractionDigits: 1 });
  private readonly time = new Intl.DateTimeFormat('pl-PL', { timeStyle: 'medium' });
  private nextPoll?: ReturnType<typeof setTimeout>;
  private expected?: { scenario: Scenario; after: number; deadline: number };

  constructor() {
    void this.refresh();
    this.destroyRef.onDestroy(() => clearTimeout(this.nextPoll));
  }

  protected formatReading(value: number): string {
    return this.number.format(value);
  }

  protected formatTime(seconds: number): string {
    return this.time.format(seconds * 1000);
  }

  protected async apply(scenario: Scenario): Promise<void> {
    const previous = this.snapshot();
    if (previous === null || this.pending()) return;

    this.pending.set(true);
    this.notice.set('Wysyłanie scenariusza…');
    try {
      const response = await fetch('/api/command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(scenario.readings),
        signal: AbortSignal.timeout(3000),
      });
      if (response.status !== 202) throw new Error('Command rejected');
      this.expected = {
        scenario,
        after: previous.updated,
        deadline: performance.now() + 7000,
      };
      this.notice.set('Scenariusz wysłany. Czekam na pomiar.');
    } catch {
      this.pending.set(false);
      this.notice.set('Nie udało się wysłać scenariusza.');
    }
  }

  private async refresh(): Promise<void> {
    try {
      const response = await fetch('/api/state', { signal: AbortSignal.timeout(1800) });
      if (!response.ok) throw new Error('State unavailable');
      const state: ApiState = await response.json();
      this.integrated.set('outdoor' in state);
      this.snapshot.set(state.ready ? state : null);
    } catch {
      this.snapshot.set(null);
    } finally {
      this.connecting.set(false);
      this.confirmScenario(this.snapshot());
      if (!this.destroyRef.destroyed) {
        this.nextPoll = setTimeout(() => void this.refresh(), 2000);
      }
    }
  }

  private confirmScenario(snapshot: Snapshot | null): void {
    const expected = this.expected;
    if (!expected) return;

    const { scenario, after, deadline } = expected;
    const readings = scenario.readings;
    const current = snapshot?.sensors;
    if (snapshot && current && snapshot.updated > after &&
        current.humidity === readings.humidity &&
        current.pm25 === readings.pm25 &&
        current.temperature === readings.temperature &&
        current.presence === readings.presence) {
      this.notice.set('Pokazano scenariusz: ' + scenario.name + '.');
    } else if (performance.now() >= deadline) {
      this.notice.set('Brak potwierdzenia scenariusza w pomiarach.');
    } else {
      return;
    }

    this.expected = undefined;
    this.pending.set(false);
  }
}
