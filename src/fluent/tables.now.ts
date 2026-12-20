import {
    Acl,
    BooleanColumn,
    DecimalColumn,
    IntegerColumn,
    StringColumn,
    Table,
} from '@servicenow/sdk/core'

/**
 * CMDB CI health & topology events ingested from Aiven Kafka
 * via ServiceNow Stream Connect for Direct Kafka (produced by nowoxide-cli).
 */
export const x_snc_lf_nowoxide_ci_event = Table({
    name: 'x_snc_lf_nowoxide_ci_event',
    label: 'NowOxide CMDB CI Event',
    allow_web_service_access: true,
    accessible_from: 'public',
    actions: ['read', 'create', 'update', 'delete'],
    schema: {
        event_id: StringColumn({
            label: 'Event ID',
            maxLength: 80,
            mandatory: true,
        }),
        ci_id: StringColumn({
            label: 'CI ID',
            maxLength: 64,
            mandatory: true,
        }),
        ci_name: StringColumn({
            label: 'CI Name',
            maxLength: 160,
        }),
        ci_class: StringColumn({
            label: 'CI Class',
            maxLength: 64,
        }),
        event_type: StringColumn({
            label: 'Event Type',
            maxLength: 40,
        }),
        severity: StringColumn({
            label: 'Severity',
            maxLength: 24,
        }),
        health_status: StringColumn({
            label: 'Health Status',
            maxLength: 24,
        }),
        latency_ms: DecimalColumn({
            label: 'Latency (ms)',
        }),
        error_rate: DecimalColumn({
            label: 'Error Rate (%)',
        }),
        blast_score: DecimalColumn({
            label: 'Blast Score',
        }),
        affected_count: IntegerColumn({
            label: 'Affected CIs',
        }),
        revenue_at_risk: DecimalColumn({
            label: 'Revenue at Risk ($/hr)',
        }),
        region: StringColumn({
            label: 'Region',
            maxLength: 40,
        }),
        source_system: StringColumn({
            label: 'Source System',
            maxLength: 80,
        }),
        event_timestamp: StringColumn({
            label: 'Event Timestamp',
            maxLength: 40,
        }),
        summary: StringColumn({
            label: 'Summary',
            maxLength: 500,
        }),
    },
})

/**
 * Historical Rust/WASM vs. JavaScript benchmark results recorded from the Lux UI.
 */
export const x_snc_lf_nowoxide_benchmark_run = Table({
    name: 'x_snc_lf_nowoxide_benchmark_run',
    label: 'NowOxide Benchmark Run',
    allow_web_service_access: true,
    accessible_from: 'public',
    actions: ['read', 'create', 'update', 'delete'],
    schema: {
        run_label: StringColumn({
            label: 'Run Label',
            maxLength: 120,
        }),
        node_count: IntegerColumn({
            label: 'CI Nodes',
        }),
        edge_count: IntegerColumn({
            label: 'Dependency Edges',
        }),
        iterations: IntegerColumn({
            label: 'Iterations',
        }),
        wasm_ms: DecimalColumn({
            label: 'Rust/WASM (ms)',
        }),
        wasm_native_ms: DecimalColumn({
            label: 'Rust/WASM Native Mem (ms)',
        }),
        js_ms: DecimalColumn({
            label: 'JavaScript (ms)',
        }),
        speedup_x: DecimalColumn({
            label: 'Speedup (x)',
        }),
        checksum_match: BooleanColumn({
            label: 'Checksum Match',
            default: true,
        }),
    },
})

// Allow authenticated users to read & record events/benchmarks from the Lux UI
Acl({
    $id: Now.ID['acl-ci-event-read'],
    type: 'record',
    table: 'x_snc_lf_nowoxide_ci_event',
    operation: 'read',
    active: true,
    admin_overrides: true,
    script: 'answer = gs.isLoggedIn();',
})

Acl({
    $id: Now.ID['acl-ci-event-create'],
    type: 'record',
    table: 'x_snc_lf_nowoxide_ci_event',
    operation: 'create',
    active: true,
    admin_overrides: true,
    script: 'answer = gs.isLoggedIn();',
})

Acl({
    $id: Now.ID['acl-bench-read'],
    type: 'record',
    table: 'x_snc_lf_nowoxide_benchmark_run',
    operation: 'read',
    active: true,
    admin_overrides: true,
    script: 'answer = gs.isLoggedIn();',
})

Acl({
    $id: Now.ID['acl-bench-create'],
    type: 'record',
    table: 'x_snc_lf_nowoxide_benchmark_run',
    operation: 'create',
    active: true,
    admin_overrides: true,
    script: 'answer = gs.isLoggedIn();',
})
