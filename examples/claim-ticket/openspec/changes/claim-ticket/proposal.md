## Why

两位值班人员可以同时打开同一张开放工单。认领结果需要在刷新与重试后保持一致。

## What Changes

增加认领操作和冲突反馈，向可见用户提供当前所有者。已有查看入口继续工作。

## Capabilities

### New Capabilities

- `ticket-claim`：在工作区范围内认领并读回工单。

### Modified Capabilities

无。

## Impact

工单详情操作、服务处理器与数据库条件写入。
