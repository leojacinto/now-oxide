import {html, css, isServer} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import '@servicenow/aiux/aiux-components-list';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {setDocumentTitle} from '../../../utils/document-title.js';

@customElement('x-snc-lf-nowoxide-list-page')
export default class ListPage extends AIUXElement {
  static properties = {
    table: {type: String},
    basePath: {type: String}
  };

  static styles = css`
    :host {
      display: contents;
    }
  `;

  static loader(ctx) {
    return {
      table: ctx?.params?.table || 'x_snc_lf_nowoxide_ci_event',
      basePath: ctx?.basePath || ''
    };
  }

  firstUpdated() {
    if (isServer) return;
    setDocumentTitle(`${i18n.getMessage('NowOxide')}: ${this.table}`);
  }

  _onRowClick(ev) {
    const sysId = ev.detail?.sys_id || ev.detail?.sysId;
    if (sysId && typeof this.navigate === 'function') {
      this.navigate(`/record/${this.table}/${sysId}`);
    }
  }

  render() {
    const tableName = this.table || 'x_snc_lf_nowoxide_ci_event';
    return html`
      <aiux-list-connected
        table=${tableName}
        @aiux-list-connected:row-clicked=${this._onRowClick}
      ></aiux-list-connected>
    `;
  }
}
