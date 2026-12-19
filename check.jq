def acceptable:
  (.events|type=="array" and all(.[]; .=="pause" or .=="approve" or .=="reject" or .=="resume" or .=="refund")) and
  (.events[0]=="pause") and
  ((.events | map(select(.!="resume"))) as $e |
    ($e==["pause"] or $e==["pause","approve","refund"] or $e==["pause","reject"]));
if type != "array" or length == 0 then error("Supply at least one case") else . end
| if (map(.id) | unique | length) != length then error("Duplicate case ID") else . end
| map(if (.id|type) != "string" or (.expected|type) != "boolean" or (.trace|type) != "object"
      then error("Malformed case") else . end
      | {id, expected, actual: (.trace | acceptable)})
| map(select(.expected != .actual))
| if length > 0 then error(tostring) else "All verdicts match" end
