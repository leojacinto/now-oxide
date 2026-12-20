import '@servicenow/sdk/global'

declare global {
    namespace Now {
        namespace Internal {
            interface Keys extends KeysRegistry {
                explicit: {
                    'acl-bench-create': {
                        table: 'sys_security_acl'
                        id: '46bcb7900338461f9aa7ed75f52efdac'
                    }
                    'acl-bench-read': {
                        table: 'sys_security_acl'
                        id: 'ee353337b69e4efa8f2659fb19eaace1'
                    }
                    'acl-ci-event-create': {
                        table: 'sys_security_acl'
                        id: '85382060728d4eb2ae112e2903c33d50'
                    }
                    'acl-ci-event-read': {
                        table: 'sys_security_acl'
                        id: '0c24495c0fc04394b813a5c48048f573'
                    }
                    'aiux-color-swatch|nowoxide': {
                        table: 'sys_aix_color_swatch'
                        id: '4c2e947ab45f192c3fa7d7d8509147dd'
                    }
                    'aiux-dependency|benchmark-panel.js': {
                        table: 'sys_aix_dependency'
                        id: 'a9d5e8906d0aec6243828fa1bfd3d328'
                        deleted: true
                    }
                    'aiux-dependency|document-title.js': {
                        table: 'sys_aix_dependency'
                        id: '2d2c352e340daa1a7e4ef1a3f1d8d3b3'
                    }
                    'aiux-dependency|mc-benchmark-panel.js': {
                        table: 'sys_aix_dependency'
                        id: 'eaf78925fe9dd5a790755696862b2ff0'
                    }
                    'aiux-experience-page-rel|x-snc-lf-nowoxide-benchmark-page': {
                        table: 'sys_aix_experience_page_rel'
                        id: '883ee3531910735d02ef22aa57d67ae8'
                    }
                    'aiux-experience-page-rel|x-snc-lf-nowoxide-home-page': {
                        table: 'sys_aix_experience_page_rel'
                        id: 'e2cfeed4277efb9c68d1c2f443ac8d09'
                    }
                    'aiux-experience-page-rel|x-snc-lf-nowoxide-list-page': {
                        table: 'sys_aix_experience_page_rel'
                        id: '52d77ca0c8deaef22fe318ee468730ca'
                    }
                    'aiux-experience-page-rel|x-snc-lf-nowoxide-record-page': {
                        table: 'sys_aix_experience_page_rel'
                        id: '2df74fe697aea537d5ae959a6909f5c8'
                    }
                    'aiux-experience-prop|appPlatform': {
                        table: 'sys_aix_experience_properties'
                        id: '8a47edd5deb19c6ca2ef9201ba4ea011'
                    }
                    'aiux-experience-prop|appTailwindCss': {
                        table: 'sys_aix_experience_properties'
                        id: 'ebbcfa96b37538e5a9eda7411830e4f6'
                    }
                    'aiux-experience|nowoxide': {
                        table: 'sys_aix_experience'
                        id: '317c5366e677c8047f3dd6378b69492c'
                    }
                    'aiux-layout-widget|lifecycle': {
                        table: 'sys_aix_widget'
                        id: '66931845c36972925b3131fd0f9f683a'
                    }
                    'aiux-m2m-widget-dep|x-snc-lf-nowoxide-benchmark-page|benchmark-panel.js': {
                        table: 'sys_aix_m2m_widget_dependency'
                        id: '8e9f084696bf9b780245e78143a15286'
                        deleted: true
                    }
                    'aiux-m2m-widget-dep|x-snc-lf-nowoxide-benchmark-page|document-title.js': {
                        table: 'sys_aix_m2m_widget_dependency'
                        id: '491323720633d2d34cc2a92bb216dfc2'
                    }
                    'aiux-m2m-widget-dep|x-snc-lf-nowoxide-benchmark-page|mc-benchmark-panel.js': {
                        table: 'sys_aix_m2m_widget_dependency'
                        id: '4b5e5466d14372115fc71cf93ba7ce57'
                    }
                    'aiux-m2m-widget-dep|x-snc-lf-nowoxide-home-page|benchmark-panel.js': {
                        table: 'sys_aix_m2m_widget_dependency'
                        id: 'c003ccbb3ae3ca571cb8be798fc5ff2c'
                        deleted: true
                    }
                    'aiux-m2m-widget-dep|x-snc-lf-nowoxide-home-page|document-title.js': {
                        table: 'sys_aix_m2m_widget_dependency'
                        id: 'a877a030d2b7b5e3548fd6065b3fbf7f'
                    }
                    'aiux-m2m-widget-dep|x-snc-lf-nowoxide-home-page|mc-benchmark-panel.js': {
                        table: 'sys_aix_m2m_widget_dependency'
                        id: '638f016430d91b6cbfdea480dc2e3d13'
                    }
                    'aiux-m2m-widget-dep|x-snc-lf-nowoxide-list-page|document-title.js': {
                        table: 'sys_aix_m2m_widget_dependency'
                        id: '5fac76d5935d7899520116bc9efe5c35'
                    }
                    'aiux-m2m-widget-dep|x-snc-lf-nowoxide-record-page|document-title.js': {
                        table: 'sys_aix_m2m_widget_dependency'
                        id: 'fcf3c687b52182493c4a03d4457012ed'
                    }
                    'aiux-page-widget|x-snc-lf-nowoxide-benchmark-page': {
                        table: 'sys_aix_widget'
                        id: 'edcf9692a0f941f6df47579bdb850469'
                    }
                    'aiux-page-widget|x-snc-lf-nowoxide-home-page': {
                        table: 'sys_aix_widget'
                        id: 'ab590694ba3cabf2084465fe407252d8'
                    }
                    'aiux-page-widget|x-snc-lf-nowoxide-list-page': {
                        table: 'sys_aix_widget'
                        id: '8da953728f59131f1e182e8d35510850'
                    }
                    'aiux-page-widget|x-snc-lf-nowoxide-record-page': {
                        table: 'sys_aix_widget'
                        id: '037ed4a28b1c92a0f77e315fdb55a63a'
                    }
                    'aiux-page|x-snc-lf-nowoxide-benchmark-page': {
                        table: 'sys_aix_page'
                        id: 'f876bdd3f77b4d991d3708dec132d37d'
                    }
                    'aiux-page|x-snc-lf-nowoxide-home-page': {
                        table: 'sys_aix_page'
                        id: 'd47b196770b4ab877305fa93f080c7ef'
                    }
                    'aiux-page|x-snc-lf-nowoxide-list-page': {
                        table: 'sys_aix_page'
                        id: 'db2c69ce31f3bc8007b92aefbf0192f9'
                    }
                    'aiux-page|x-snc-lf-nowoxide-record-page': {
                        table: 'sys_aix_page'
                        id: '83b3013301d7b746cec5c778feb70400'
                    }
                    'aiux-project|x_snc_lf_nowoxide': {
                        table: 'sys_aix_project'
                        id: '42f2815f4f0d5da5e7dff603c51855c6'
                    }
                    'aiux-theme|nowoxide': {
                        table: 'sys_aix_theme'
                        id: '5bb17204b8ee9e9a61e19dc286e44888'
                    }
                    bom_json: {
                        table: 'sys_module'
                        id: '138f95f8063148029be76ef53f132073'
                    }
                    'nowoxide-guide-public': {
                        table: 'sys_public'
                        id: '396693a4c03246aaae9a072db104ad8d'
                    }
                    package_json: {
                        table: 'sys_module'
                        id: '3af60ee04d1e4958aa6ae88d77fb53ce'
                    }
                }
                composite: [
                    {
                        table: 'sys_documentation'
                        id: '182d6686b9e04da8aacc9e8f79b0b6f3'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'latency_ms'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '195f541b26e44e7b948596fff5396108'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'speedup_x'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '19a9aa24eca84c8984613bdc79c0423e'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'run_label'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '1a5c3144175b40629f63616576331c59'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'event_timestamp'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '1c7802bf19954841b71c65e5fb75780c'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'ci_id'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '233bd8e6967e4ef78d7c6f4d395a7bdf'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'NULL'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '236ea1c7d85c462fa4a6c6f8cc6f00f4'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'revenue_at_risk'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '241e5c59b5a34fb1becd9f2cd3e2e50c'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'event_type'
                        }
                    },
                    {
                        table: 'sn_glider_source_artifact_m2m'
                        id: '247daaa6af964ca88cac1b599d69ebcf'
                        key: {
                            application_file: '42f2815f4f0d5da5e7dff603c51855c6'
                            source_artifact: '6be787859a3b46b68a18b3b886c8bd2c'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '274bf9dda15442c89fed6fa6a1aa2143'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'region'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '3bb4558381e0435ca22900b7471acaae'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'event_id'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '48dbc83e03b4413e8518f515678f9520'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'event_id'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '4bd1f54882f14608930be2d51c192f00'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'checksum_match'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '4dc6db024a1840a5b449bce1ccf64888'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'node_count'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '543516d458414ad18e74ca06e5d0389c'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'source_system'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '585df9fc95b3404fa2781b406dc88be5'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'source_system'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '611a429db33b48198355c5b6736821f9'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'iterations'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '65192967aeae494da779ce621f344ffc'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'run_label'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '674ad0b143fe4b5093ba944983ba61ab'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'error_rate'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '6ad50042ec7b4a6d8d218cd990554ff3'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'edge_count'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '6bdd65278ccd400481dbaf1f620eac4c'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'severity'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sn_glider_source_artifact'
                        id: '6be787859a3b46b68a18b3b886c8bd2c'
                        key: {
                            name: 'aiux-source 42f2815f4f0d5da5e7dff603c51855c6'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '6e174de62b8d4d06a3eaebb1c3ea358d'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'ci_class'
                            language: 'en'
                        }
                    },
                    {
                        table: 'ua_table_licensing_config'
                        id: '6f79b6606b5945ab8ca99c1c4b4ddafa'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '75f8d1458d924edab51e255d0814b73e'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'health_status'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '7aaeadcafa0041d59825cb4e1d78f2d2'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'js_ms'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '7e9310d03f47416997bef6d5031718c6'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'affected_count'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '7eabe827b3c748df837eb6aacae1ffbd'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'latency_ms'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '82408f0d4db040279eed34ca9d218128'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'event_timestamp'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '8755ef5d82714e4688d7c824f3b13ab6'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'js_ms'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '893ac438a20840c29b831acf96f9cfa9'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'severity'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '8a1afc7aeae24f46a98f8a588cfc768c'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'ci_id'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '8d4ea0ab0ec44f02abd841c5a96c5d49'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'event_type'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '8f1b054a6765497e8b932f42a0aed059'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'affected_count'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '8fa970ad76574acd9c4c6da04eb4cce5'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'NULL'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '8fae80bac12c439b93da8ba3361f94a5'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'blast_score'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '9109d4b33b084cf9ab5192c1044a2fec'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'iterations'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: '9853c67d4e6644dda51cb062e97ed2b3'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'error_rate'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: '9b1a02ca559f436894306c8492e4144e'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'NULL'
                        }
                    },
                    {
                        table: 'sys_ui_page'
                        id: 'a565df69dbec4a2a8ae48c9ac3b303d5'
                        key: {
                            endpoint: 'x_snc_lf_nowoxide_guide.do'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'aa3eed1571e941428b8a7f63f783e2c7'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'checksum_match'
                        }
                    },
                    {
                        table: 'sys_db_object'
                        id: 'aae0f3bcdbb045ccbe66de9943e97d07'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: 'b0153d5baae241c1af79bfb1c212e534'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'ci_name'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'b196361b0f3a4fd2a51f285cb2fe0a3d'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'health_status'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: 'b475168f08084f64a9ca6879839017f3'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'summary'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'b589b785de094450b10488e29ddfd2cb'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'wasm_ms'
                        }
                    },
                    {
                        table: 'ua_table_licensing_config'
                        id: 'b699d6b4d4c4460d818d9125c872cfac'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'bd8133c2586442fe9e9a65b71f95610e'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'ci_name'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'c740e16c37b44c87bd92b2b75e1d801b'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'node_count'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'd2451e60781e49e69c7eef27162c5dd1'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'ci_class'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: 'db1d2837dc5c4b679a8331ea69536472'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'wasm_native_ms'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: 'db68581ccc614ecdb2be356c58adfa6a'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'edge_count'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'e40d6dbecabb49eca17fb71c0ec67599'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'summary'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'e590fc2937874df38db4c18eaab703d1'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'speedup_x'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: 'ec79843332f147ed9334265c0f683af5'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'revenue_at_risk'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: 'ed40381bc9764a42a07f6db5ae8834c5'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'wasm_ms'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: 'ef34c995603e436ab6d86802e5429e45'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'region'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'f04474a258974c89af464a7ab22ca614'
                        key: {
                            name: 'x_snc_lf_nowoxide_ci_event'
                            element: 'blast_score'
                        }
                    },
                    {
                        table: 'sys_documentation'
                        id: 'f4e3b16170204cf296f4bb0ca3eed624'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'NULL'
                            language: 'en'
                        }
                    },
                    {
                        table: 'sys_dictionary'
                        id: 'f581e9a3a8a94169a10764e0283e6d09'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                            element: 'wasm_native_ms'
                        }
                    },
                    {
                        table: 'sys_db_object'
                        id: 'f8c03b2c58c540d9bbe5d5fa4f075f54'
                        key: {
                            name: 'x_snc_lf_nowoxide_benchmark_run'
                        }
                    },
                ]
            }
        }
    }
}
