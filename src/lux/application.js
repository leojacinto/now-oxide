import {navLayoutContext} from '@servicenow/aiux/aiux-components-nav';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {NowOxideTheme} from './theme.js';

/** Official Karuna base icon names (Karuna auto-appends -outline/-fill). */
const NAV_ITEMS = [
  {icon: 'dashboard-dial', title: 'Monte Carlo Change & SLA Impact', path: '/home'},
  {icon: 'chart-bar-vertical', title: 'JS vs WASM Benchmark', path: '/benchmark'},
  {icon: 'document-blank', title: 'Active Changes', path: '/list/change_request'},
  {icon: 'checklist', title: 'Benchmark Runs', path: '/list/x_snc_lf_nowoxide_benchmark_run'}
];

export function resolveActivePath(pagePath) {
  if (!pagePath) return '';
  const record = pagePath.match(/^\/record\/([^/]+)/);
  return record ? `/list/${record[1]}` : pagePath;
}

export default {
  appTheme: NowOxideTheme,
  applicationLayout: 'aiux-nav-layout',

  setup(ctx) {
    const activePath = resolveActivePath(ctx?.pagePath);

    navLayoutContext.set({
      ...navLayoutContext.get(),
      appTitle: i18n.getMessage('NowOxide'),
      features: {
        menus: false,
        logo: true,
        userSession: false,
        profile: true,
        helpPanel: false,
        chat: ctx?.chat?.enabled === true
      },
      items: NAV_ITEMS.map(item => ({
        icon: item.icon,
        title: i18n.getMessage(item.title),
        action: {type: 'navigate', path: item.path},
        ...(activePath === item.path && {active: true})
      })),
      defaultLogoFull: 'servicenow',
      defaultLogoIcon: 'servicenow'
    });
  },

  teardown() {
    navLayoutContext.set({
      items: [],
      defaultLogoFull: null,
      defaultLogoIcon: null
    });
  }
};
