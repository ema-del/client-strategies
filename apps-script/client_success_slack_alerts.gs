/**
 * Pacow Client Success Tracker -> Slack alerts (#client-upsells)
 * Accelerator clients only. Course clients are skipped.
 *
 * - One Slack message per client per run (all of that client's alerts together).
 * - Quiet first week after going live: only health dips and the Monday digest post.
 * - previewAll(): shows everything it would post once the quiet week is over. Never posts.
 * - Starts in DRY_RUN (logs only, posts nothing).
 */
const CONFIG = {
  WEBHOOK_URL: '',          // Slack incoming webhook for #client-upsells
  DRY_RUN: true,            // true = log only. Set false when Ema says go.
  TEST_CLIENT: 'Ascentia Academy',  // used by testOneClient()
  QUIET_DAYS: 7,           // after going live, only dips + Monday digest for this many days
  MAX_POSTS_PER_RUN: 12,    // max client messages per run, the rest wait for the next run
  CLIENTS_TAB: 'Clients',
  SETTINGS_TAB: 'Settings',
};

const QUIET_TYPES = ['dip', 'digest', 'milestone-up'];

// Run once before going live: wipes the script's memory (what it already sent, last health/milestone)
function resetMemory() {
  PropertiesService.getScriptProperties().deleteAllProperties();
  Logger.log('Memory cleared.');
}

// If-Then Playbook hints per milestone (from the Accelerator Client Journey board)
const STAGE_HINT = {
  1: 'Strategy not reviewed, info missing, or pushing back. Inputs in but not approved? Get the approval.',
  2: 'Access, funnel or tracking gap blocks testing. Mostly done, 1 approval or test open? Close it.',
  3: 'Creative or approvals missing, cannot launch. Nearly ready, 1 last thing open? Chase it.',
  4: 'Low leads / no booked calls, or low lead quality / booked but none attended.',
  5: 'No booked, no attended, no sales (quality issue), or calls attended but not close to selling (skills gap).',
  6: 'Selling slowly, ad spend not recovered. Check close rate and cost per call.',
  7: 'Spend recovered but not ROI positive yet. Open the If-Then Playbook.',
};

function runDaily() { run_({ dry: CONFIG.DRY_RUN, quiet: null }); }
function previewAll() { run_({ dry: true, quiet: false }); }
// One-time REAL post for one client (TEST_CLIENT). Posts to Slack with a [TEST] tag.
// Does not save anything to memory, so it never affects the real run.
function testOneClient() { run_({ dry: false, quiet: false, test: true, only: CONFIG.TEST_CLIENT }); }

function run_(opts) {
  const ss = SpreadsheetApp.getActive();
  const cfg = readSettings_(ss);
  const clients = readClients_(ss).filter(c =>
    c.Status === 'Active' && /^accelerator/i.test(c.Offer));
  const props = PropertiesService.getScriptProperties();
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const alerts = [];

  clients.forEach(c => {
    const name = c.Client, day = Number(c['Day #']) || 0;
    const ms = parseInt(String(c.Milestone), 10) || 0;
    const add = (type, cooldownDays, text, keySuffix) =>
      alerts.push({ key: name + '|' + type + (keySuffix || ''), type, client: name,
        csm: c.CSM, head: `${c.Milestone || 'no milestone'}, day ${day}`, cooldownDays, text });

    // 1. Health dip (change since last run)
    const rank = { Green: 0, Yellow: 1, Red: 2 };
    const prev = props.getProperty(name + '|health');
    if (c.Health) {
      if (prev && rank[c.Health] > rank[prev]) {
        add('dip', 9999,
          `:chart_with_downwards_trend: Dropped from ${prev} to ${c.Health}. ` +
          `Yellow left alone turns Red. Open the If-Then Playbook and fix the first blocker today.`,
          '-' + prev + '-' + c.Health + '-' + fmt_(today));
      }
      if (!opts.dry && !opts.test) props.setProperty(name + '|health', c.Health);
    }

    // 2. Churn risk: Red 14+ days or Yellow 21+ days
    const since = parseDate_(c['Health since']);
    const days = since ? Math.floor((today - since) / 864e5) : 0;
    if ((c.Health === 'Red' && days >= cfg.churnRed) ||
        (c.Health === 'Yellow' && days >= cfg.churnYellow)) {
      add('churn', 7,
        `:rotating_light: ${c.Health} for ${days} days. Churn risk.` +
        (c['Next steps'] ? `\nLast note: ${c['Next steps']}` : '') +
        `\nBook a call this week and write down what is blocking them.`);
    }

    // 3. Stage behind schedule (Progress column already compares Day # to the Guide tab)
    if (c.Progress === 'Red' || c.Progress === 'Yellow') {
      add('stage-' + c.Progress, 7,
        `${c.Progress === 'Red' ? ':red_circle:' : ':large_yellow_circle:'} Behind on ${c.Milestone} ` +
        `(progress ${c.Progress}). ${STAGE_HINT[ms] || ''}`);
    }

    // 4. Ads not live: still on milestone 1-2 after 21 days
    const end = parseDate_(c['End date']);
    const left = end ? Math.round((end - today) / 864e5) : null;
    if (ms > 0 && ms < 3 && day > 21) {
      add('ads-not-live', 3,
        `:hourglass_flowing_sand: Ads still not live. Chase the blocker.\n` +
        `• On us: fix it today and tell them: "On us: [what's happening], ads go live on [date]."\n` +
        `• On them: tag them with what we need and a date. ` +
        (left !== null && left >= 0 ? `Their graduation is still on ${fmtDate_(end)}.` : `Their end date has passed, set a new one.`) +
        `\nAdd the tag ads-live the day ads launch.`);
    }

    // 5. RGAs only when Green and 30+ days. Order: referral, then testimonial, then review.
    const notAsked = f => /not asked/i.test(String(c[f]));
    // Wins: only when the milestone moves up since the last run (no stale celebrations)
    const prevMs = Number(props.getProperty(name + '|ms'));
    if (prevMs && ms > prevMs) {
      add('milestone-up', 9999, `:tada: Moved up to ${c.Milestone}. Log the win in the tracker and celebrate it in Slack.` +
        (ms === 5 ? ` First sale: nothing to sell yet, just deliver.` : ''), '-' + ms);
    }
    if (ms && !opts.dry && !opts.test) props.setProperty(name + '|ms', String(ms));
    if (c.Health === 'Green' && day >= cfg.rgaAfter) {
      if (notAsked('Referral')) {
        add('rga-referral', 7,
          `:star: Green and ${day} days in. Ask for a *referral* now.\n` +
          `Ask: "Who do you know who could use paid ads to scale?" Get the name, put it in Next steps, follow up in 1-2 weeks.`);
      } else if (notAsked('Testimonial')) {
        add('rga-testimonial', 7,
          `:star: Green and referral is done. Ask for a *testimonial* on the next call.\n` +
          `Record at the end of the call: where were you before, where are you now, what else changed?`);
      } else if (notAsked('Review')) {
        add('rga-review', 7, `:star: Green and referral + testimonial are done. Ask for a *review* now.`);
      }
    }

    // 6. Contract dates: ended but still Active, renewals, upsells
    if (end) {
      const renewed = /renew/i.test(String(c.Renewal));
      if (left < 0) {
        add('contract-ended', 14,
          `:calendar: Contract ended ${fmtDate_(end)} (${-left} days ago) but they are still Active. ` +
          `Renew them, or mark them Inactive in the tracker.`);
      }
      if (!renewed && left >= 0 && left <= cfg.renewalYellow && left > cfg.renewalRed) {
        add('renewal-yellow', 9999,
          `:repeat: ${left} days left (ends ${fmtDate_(end)}). Time to book the Strategy Review.\n` +
          `Send the 3 questions. Collect the proof: profitable weeks, steady cost per call. Pick Green, Yellow or Red before the call.`);
      }
      if (!renewed && left >= 0 && left <= cfg.renewalRed) {
        add('renewal-red', 5,
          `:alarm_clock: Only ${left} days left (ends ${fmtDate_(end)}). Strategy Review booked? If not, book it today.`);
      }
      if (/extended/i.test(String(c.Offer)) && left >= 0 && left <= 30) {
        add('extended-end', 9999,
          `:repeat: Extension ends in ${left} days. Book the Keep Momentum call ` +
          `(or a wrap-up call if the guarantee was not hit because of us).`);
      }
    }
    if (day >= 85 && day <= 95) {
      add('day90', 9999, `:speech_balloon: Around day 90. Sales says it once: there is a Strategy Review to plan what's next.`);
    }
  });

  // 7. Capacity per CSM
  const load = {};
  clients.forEach(c => load[c.CSM] = (load[c.CSM] || 0) + 1);
  Object.keys(load).forEach(csm => {
    const max = cfg.max[csm];
    if (max && load[csm] > max) {
      alerts.push({ key: 'capacity|' + csm, type: 'capacity', client: null, cooldownDays: 14,
        text: `:balance_scale: *${csm}* has ${load[csm]} Accelerator clients (max ${max}). Move some to a CSM with room.` });
    }
  });

  // 8. Monday digest
  if (today.getDay() === 1 || opts.dry && opts.quiet === false) {
    alerts.unshift({ key: 'digest|' + fmt_(today), type: 'digest', client: null, cooldownDays: 9999,
      text: digest_(clients, cfg, today) });
  }

  post_(opts.only ? alerts.filter(a => a.client === opts.only) : alerts, props, today, opts);
}

function digest_(clients, cfg, today) {
  const by = h => clients.filter(c => c.Health === h).length;
  const risks = clients.filter(c => {
    const s = parseDate_(c['Health since']); const d = s ? Math.floor((today - s) / 864e5) : 0;
    return (c.Health === 'Red' && d >= cfg.churnRed) || (c.Health === 'Yellow' && d >= cfg.churnYellow);
  }).map(c => c.Client);
  const renewals = clients.filter(c => { const e = parseDate_(c['End date']); return e && e >= today && (e - today) / 864e5 <= cfg.renewalYellow; })
    .map(c => c.Client);
  const ended = clients.filter(c => { const e = parseDate_(c['End date']); return e && e < today; }).map(c => c.Client);
  return `:clipboard: *Monday client success*\n` +
    `Accelerator clients: ${clients.length} (Green ${by('Green')}, Yellow ${by('Yellow')}, Red ${by('Red')})\n` +
    `Churn risks: ${risks.join(', ') || 'none'}\n` +
    `Renewals in the next ${cfg.renewalYellow} days: ${renewals.join(', ') || 'none'}\n` +
    `Contract ended, still Active: ${ended.join(', ') || 'none'}`;
}

function post_(alerts, props, today, opts) {
  // Quiet period: starts the first time it runs live
  let quiet = opts.quiet;
  if (quiet === null) {
    let start = props.getProperty('liveSince');
    if (!start && !opts.dry) { start = today.toISOString(); props.setProperty('liveSince', start); }
    quiet = !start || (today - new Date(start)) / 864e5 < CONFIG.QUIET_DAYS;
  }

  let fresh = alerts.filter(a => {
    const last = props.getProperty('sent|' + a.key);
    return !last || (today - new Date(last)) / 864e5 >= a.cooldownDays;
  });
  if (quiet) fresh = fresh.filter(a => QUIET_TYPES.indexOf(a.type) > -1);

  // one message per client
  const messages = [];
  const byClient = {};
  fresh.forEach(a => {
    if (!a.client) { messages.push({ text: a.text, items: [a] }); return; }
    if (!byClient[a.client]) {
      byClient[a.client] = { items: [], head: `*${a.client}* (${a.csm}) · ${a.head}` };
      messages.push(byClient[a.client]);
    }
    byClient[a.client].items.push(a);
  });
  messages.forEach(m => { if (!m.text) m.text = m.head + '\n\n' + m.items.map(i => i.text).join('\n\n'); });

  const now = messages.slice(0, CONFIG.MAX_POSTS_PER_RUN);
  const waiting = messages.length - now.length;
  now.forEach(m => {
    send_(opts.test ? ':test_tube: *[TEST, ignore]* ' + m.text : m.text, opts.dry);
    if (!opts.dry && !opts.test) m.items.forEach(a => props.setProperty('sent|' + a.key, today.toISOString()));
  });
  if (waiting > 0) send_(`+${waiting} more clients waiting. They post on the next run.`, opts.dry);
  Logger.log(`${now.length} messages ${opts.dry ? '(dry run, nothing sent)' : 'sent'}` +
    `${quiet ? ' [quiet period: dips + digest only]' : ''}`);
}

function send_(text, dry) {
  if (dry || !CONFIG.WEBHOOK_URL) { Logger.log('[DRY RUN] ' + text + '\n'); return; }
  UrlFetchApp.fetch(CONFIG.WEBHOOK_URL, {
    method: 'post', contentType: 'application/json',
    payload: JSON.stringify({ text }),
  });
}

// ---------- readers ----------
function readClients_(ss) {
  const rows = ss.getSheetByName(CONFIG.CLIENTS_TAB).getDataRange().getValues();
  const h = rows.findIndex(r => r[0] === 'Client' && r.indexOf('Day #') > -1);
  const head = rows[h];
  return rows.slice(h + 1).filter(r => r[0]).map(r => {
    const o = {}; head.forEach((k, i) => { if (k) o[k] = r[i]; }); return o;
  });
}

function readSettings_(ss) {
  const v = ss.getSheetByName(CONFIG.SETTINGS_TAB).getDataRange().getValues();
  const get = re => { const r = v.find(x => re.test(String(x[1]))); return r ? Number(r[2]) : null; };
  const max = {};
  v.forEach(r => { const m = /^Max clients: (.+)$/.exec(String(r[1])); if (m) max[m[1].trim()] = Number(r[2]); });
  return {
    churnRed: get(/Red for/) || 14, churnYellow: get(/Yellow for/) || 21,
    rgaAfter: get(/Ask for an RGA/) || 30,
    renewalYellow: get(/Renewal: Yellow/) || 45, renewalRed: get(/Renewal: Red/) || 21,
    max,
  };
}

// ---------- dates ----------
function parseDate_(v) {
  if (v instanceof Date) { const d = new Date(v); d.setHours(0, 0, 0, 0); return d; }
  const m = /(\d{1,2})\s+([A-Za-z]{3})[a-z]*\s+(\d{2,4})/.exec(String(v || ''));
  if (!m) return null;
  const mon = ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'].indexOf(m[2].toLowerCase());
  const y = Number(m[3]) < 100 ? 2000 + Number(m[3]) : Number(m[3]);
  return new Date(y, mon, Number(m[1]));
}
const fmt_ = d => Utilities.formatDate(d, Session.getScriptTimeZone(), 'yyyy-MM-dd');
const fmtDate_ = d => d ? Utilities.formatDate(d, Session.getScriptTimeZone(), 'd MMM yyyy') : '[date]';

// Run once to schedule: every day around 9am
function installTrigger() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('runDaily').timeBased().everyDays(1).atHour(9).create();
}
