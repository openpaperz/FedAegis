x = 10:10:200;
my = [1.86, 1.55, 1.33, 1.16, 1.05, 0.96, 0.88, 0.83, 0.78, 0.74, 0.70, 0.68, 0.65, 0.63, 0.62, 0.60, 0.58, 0.57, 0.56, 0.55];
krum = [1.92, 1.64, 1.43, 1.27, 1.16, 1.07, 1.00, 0.94, 0.89, 0.85, 0.81, 0.78, 0.75, 0.73, 0.71, 0.69, 0.67, 0.66, 0.64, 0.63];
user = [1.92, 1.63, 1.43, 1.27, 1.15, 1.06, 0.99, 0.93, 0.89, 0.84, 0.81, 0.78, 0.75, 0.72, 0.70, 0.69, 0.67, 0.65, 0.64, 0.63];
avg = [1.99, 1.74, 1.55, 1.39, 1.27, 1.18, 1.10, 1.04, 0.98, 0.93, 0.89, 0.86, 0.83, 0.80, 0.78, 0.75, 0.74, 0.72, 0.70, 0.69];
dp = [2.13, 1.98, 1.74, 1.52, 1.40, 1.22, 1.21, 1.11, 1.08, 0.99, 0.95, 0.96, 0.88, 0.88, 0.86, 0.86, 0.79, 0.87, 0.79, 0.77];

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;
77   77   77;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg
dpc = colors(5, :); % dp-brem

% mc = [62, 107, 7] / 255;
% kc = [237, 177, 32] / 255;
% uc = [126, 47, 142] / 255;
% ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot five lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'FedAegis');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');
plot(x, dp, '-', 'Marker', 'd', 'Color', dpc, 'LineWidth', 1.5, 'DisplayName', 'DP-BREM');

legend('Location', 'Best', 'FontWeight', 'bold');

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([10, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.5, 2.25]); % Set the axis limits.
yticks(0.4:0.3:2.2); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/mnist_base_train_loss.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
