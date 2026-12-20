import {html, css, isServer} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import '@servicenow/aiux/aiux-components-record';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {setDocumentTitle} from '../../../../utils/document-title.js';

@customElement('x-snc-lf-nowoxide-record-page')
export default class RecordPage extends AIUXElement {
  static properties = {
    table: {type: String},
    sysId: {type: String}
  };

  static styles = css`
    :host {
      display: block;
      height: 100%;
    }
  `;

  static loader(ctx) {
    return {
      table: ctx?.params?.table || 'x_snc_lf_nowoxide_ci_event',
      sysId: ctx?.params?.id || ''
    };
  }

  firstUpdated() {
    if (isServer) return;
    setDocumentTitle(`${i18n.getMessage('NowOxide Record')}: ${this.table}`);
  }

  render() {
    return html`
      <aiux-record-connected
        table=${this.table}
        sys-id=${this.sysId}
        .onOpenRecord=${(tbl, id) => {
          if (typeof this.navigate === 'function') {
            this.navigate(`/record/${tbl}/${id}`);
          }
        }}
      ></aiux-record-connected>
    `;
  }
}
