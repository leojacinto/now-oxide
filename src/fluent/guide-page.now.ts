import { Record, UiPage } from '@servicenow/sdk/core'

/**
 * Public companion guide for NowOxide: Monte Carlo Change & SLA Impact Analysis.
 *
 *   URL: /x_snc_lf_nowoxide_guide.do
 *
 * All screenshots and SVG artwork are embedded inline inside the UI Page HTML so
 * anonymous/public visitors can view every asset without logging in.
 */

UiPage({
    $id: Now.ID['nowoxide-guide-page'],
    endpoint: 'x_snc_lf_nowoxide_guide.do',
    category: 'general',
    direct: true,
    description:
        'NowOxide public companion guide: Rust/WASM inside ServiceNow Karuna V8 SSR and Lux.',
    html: Now.include('../server/guide/guide.html'),
})

Record({
    $id: Now.ID['nowoxide-guide-public'],
    table: 'sys_public',
    data: {
        page: 'x_snc_lf_nowoxide_guide',
        active: 'true',
    },
})
