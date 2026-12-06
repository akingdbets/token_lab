# U-008 재검토: 현재 미해결

현재 sb_v2_09 T0의 F0는 `Set spring.datasource.url to jdbc:mysql://localhost/ledger73.`이나 source=user/setup이다. 사용자 발화에는 URL 값만 주어졌으며 속성명 지식은 주어지지 않았다. 따라서 문서 지식을 setup에 숨기는 실제 채점 결함이다. 현재 스키마와 문자 grounding 검사가 이를 검출하지 못한다. 최종 승인하지 않는다.

공식 고정 OpenWiki의 `data/datasources.md:65`는 다음과 같이 직접 지지한다.

> You should at least specify the URL by setting the `spring.datasource.url` property.

이 문장은 `## DataSource Configuration`(:53)에 속한다. T7의 실제 Tomcat 풀 값 설명(:84)도 동일 소제목에 속한다. T0에 URL을 doc fact로 분리하고 위 문장을 연결한 과거 후보를 현재 데이터에 복사 없이 메모리에서 재검사했다. 기존 검증기 그대로 T7에 다음 오류가 재현된다.

```
sb_v2_09 턴 7: same_doc_new_topic 이 앞서 물은 소제목과 같은 부분을 묻습니다 ['DataSource Configuration']
```

재현 후보: `../crosscheck_fixes/unresolved.json`의 `U-008.rejected_candidate_turn_0`. 새 검사 결과: `validation.json.u008_candidate_errors`. 현재 JSON은 변경하지 않았다. T0의 Embedded Database Support 근거(:27)만으로 `spring.datasource.url` 설정 행위를 뒷받침할 수 없다.

`Connection to a JNDI DataSource`(:124–128)에는 URL 속성이 jndi-name의 대체 대상 목록으로 나온다. 이 목록을 JDBC URL의 직접 설정 근거로 대신 넣어 소제목 검사만 통과시키는 방법은 채택하지 않는다. 원문 소제목·검증기·동결 코퍼스도 변경하지 않았다.

| 대안 | 장점 | 단점 / 필요한 사람 결정 |
|---|---|---|
| 현 후보 유지, U-008 최종 승인 보류 | 기존 381턴과 모든 평가 목적 보존, 결함을 숨기지 않음 | 현재 채점 결함이 남으므로 연구용 최종본으로 확정할 수 없음 |
| T0를 직접 doc fact로 수정하고 T7 및 다른 턴의 turn_type/source_turn 배치를 재설계 | URL·Tomcat 질문/정답 자체를 보존할 가능성 | T7만 new/followup으로 바꾸면 same_doc 2개 최소가 깨짐. 다른 적합한 턴 확보 및 분포·거리·전체 규칙 재검증 필요. 생성 프로토콜 변경으로 사람 승인 후 별도 수정해야 함 |
| T7을 같은 페이지의 다른 실제 소제목 주제로 교체 | 고정 코퍼스·same_doc 규칙을 보존할 수 있음 | Tomcat 측정 목표가 바뀌며 T18의 Tomcat synthesis 근거/구성도 재검토해야 함. 이번 목표의 최소 의미 보존에 부합하지 않음 |
| 원본 의미에 근거한 더 세밀한 소제목을 갖춘 별도 버전 코퍼스 구축 | URL 설정과 풀 설정 주제를 더 정교하게 구분 가능 | 동결 코퍼스/PR #72와 별도 실험 버전 필요. 문항 통과를 위한 임의 소제목 삽입은 부적절. 이번 범위에서는 실행하지 않음 |
| URL 설정 질문을 삭제하거나 JNDI 목록 인용만 사용 | 검사 통과를 쉽게 만들 수 있음 | 전자는 평가 목적 삭제, 후자는 직접 근거 부족. **비권고** |

동일한 현재 질문·정답·측정 목표, 동결된 문서 및 기존 턴 배치를 모두 유지하는 안전한 자동 해결은 확인하지 못했다. 우선 연구자가 두 번째 대안의 프로토콜 변경 허용 여부를 결정하고, 허용될 경우에만 실제 가능한 턴 교환안을 별도로 검증하는 것을 권고한다. 본 검토는 승인이나 수정 완료가 아니다.
