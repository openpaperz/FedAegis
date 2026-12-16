%% plot latency

varNames = {'w_dim','latency(s)'};
varTypes = {'string','double'};
delimiter = ',';
dataStartLine = 2;
extraColRule = 'ignore';
opts = delimitedTextImportOptions('VariableNames',varNames,...
  'VariableTypes',varTypes,...
  'Delimiter',delimiter,...
  'DataLines', dataStartLine,...
  'ExtraColumnsRule',extraColRule);
latency_p = readtable('latency-prover.csv', opts);
latency_v = readtable('latency-verifier.csv', opts);

y = [latency_p.latency_s_ latency_v.latency_s_];

b = bar(latency_p.w_dim, y);

xtips1 = b(1).XEndPoints;
ytips1 = b(1).YEndPoints;
labels1 = sprintfc('%.1f', b(1).YData);
text(xtips1,ytips1,labels1,'HorizontalAlignment','center',...
  'VerticalAlignment','bottom')
xtips2 = b(2).XEndPoints;
ytips2 = b(2).YEndPoints;
labels2 = sprintfc('%.1f', b(2).YData);
text(xtips2,ytips2,labels2,'HorizontalAlignment','center',...
  'VerticalAlignment','bottom')

legend({'Prover latency','Verifier latency'},...
  'Location','northwest');
xlabel('Weight dimension');
ylabel('Latency (s)');

ax = gca;
exportgraphics(ax, 'latency-pv.pdf');

% =====
%% plot proof size
proof_size = [5665, 8314, 143990, 1914450]/1024;
b = bar(latency_p.w_dim, proof_size);

xtips1 = b.XEndPoints;
ytips1 = b.YEndPoints;
labels1 = sprintfc('%.1fKB', b.YData);
text(xtips1,ytips1,labels1,'HorizontalAlignment','center',...
  'VerticalAlignment','bottom')

legend('Proof size (KB)', 'Location','northwest');
xlabel('Weight dimension');
ylabel('Proof size (KB)');

ax = gca;
exportgraphics(ax, 'proofsize-pv.pdf');

% =====
%% plot latency of parallel
latency_p = readtable('latency-prover-parallel.csv', opts);
latency_v = readtable('latency-verifier-parallel.csv', opts);

y = [latency_p.latency_s_ latency_v.latency_s_];

b = bar(latency_p.w_dim, y);

xtips1 = b(1).XEndPoints;
ytips1 = b(1).YEndPoints;
labels1 = sprintfc('%.1f', b(1).YData);
text(xtips1,ytips1,labels1,'HorizontalAlignment','center',...
  'VerticalAlignment','bottom')
xtips2 = b(2).XEndPoints;
ytips2 = b(2).YEndPoints;
labels2 = sprintfc('%.1f', b(2).YData);
text(xtips2,ytips2,labels2,'HorizontalAlignment','center',...
  'VerticalAlignment','bottom')

legend({'Prover latency parallel','Verifier latency parallel'});
xlabel('Cores');
ylabel('Latency (s)');

ax = gca;
exportgraphics(ax, 'latency-pv-parallel.pdf');
